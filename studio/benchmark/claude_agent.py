"""Claude-provider variant of the GeoTree recovery agent (text create tasks).

Same observation, action validation, FreeCAD execution and evidence feedback as
studio.benchmark.e06_agent. The Codex and DeepSeek paths keep using e06_agent unchanged.
Differences, matching the official CAD Bench V3 budget: no decision, CAD-run, token or
per-call limit; only the 9000 s agent time limit.
"""
import asyncio,hashlib,json,os,time

from pathlib import Path
from geotree.enhanced_agent_l import TextExecutor,EnhancedFeedback
from geotree.decision_bridge import DEFAULT_OUTPUTS
from geotree.nosearch import ActionValidator,FeedbackRecorder,NoSearch,ObservationBuilder
from geotree.paired_agent import atomic,Mailbox
from studio.benchmark.e06_agent import ArtifactFeedback,RecoveryAgent

AGENT_SEC=int(os.environ.get('E06_AGENT_SEC','9000'))
MARGIN_SEC=60  # finish cleanly before Harbor's own agent timeout

class DeadlineMailbox(Mailbox):
    """A decision may use all remaining trial time."""
    async def propose(self,obs):
        i=obs['turn'];end=self.budget.end
        atomic(self.root/f'observation-{i}.json',dict(observation=obs,deadline=end))
        path=self.root/f'action-{i}.json'
        while time.time()<end:
            if (self.root/'relay-error.json').exists():raise RuntimeError('relay_error')
            if path.exists():
                if path.stat().st_size>65536:raise ValueError('oversize reply')
                packet=json.loads(path.read_bytes())
                return packet['action'],packet['usage']
            await asyncio.sleep(.15)
        raise TimeoutError('trial_deadline')

class UncappedExecutor(TextExecutor):
    """The shared Executor refuses a third CAD run; count runs but do not cap them."""
    async def execute(self,p):
        if p.action=='check_workspace':return await super().execute(p)
        used,self.budget.cad=self.budget.cad,0
        try:return await super().execute(p)
        finally:self.budget.cad+=used

class ClaudeRuntime:
    def __init__(self,provider,executor,recorder,budget,outputs=DEFAULT_OUTPUTS):
        self.provider,self.executor,self.recorder,self.budget,self.outputs=provider,executor,recorder,budget,outputs

    async def run(self,instruction):
        history=[];status='trial_deadline';n=0;last_code='';turn=0
        try:
            while self.budget.remaining()>1:
                obs=ObservationBuilder().build(instruction,history,turn,turn+1000)
                obs['allowed_actions']=['run_freecad','done']
                obs['workspace']='PASS: container workspace writable and setup complete'
                obs['time_remaining_sec']=int(self.budget.remaining())
                if last_code:obs['last_cad_script']=last_code
                obs['script_policy']=obs['script_policy'].replace('Straight-line Python only:','Bounded Python (loops and conditionals allowed):').replace(
                    ' A rejection consumes one decision; use returned error to correct within remaining budget.',' If rejected, use the returned error to correct the script.')
                if os.environ.get('E06_VALIDATOR_HINT')=='1':
                    obs['script_policy']+=' Do not put slash characters into any string except the exact save path; inside FreeCAD expression strings use times 0.5 instead of division by 2, and avoid using paths in comments passed as strings; never use setattr or getattr. Arithmetic division in Python numeric expressions is allowed.'
                self.recorder.record('observation',obs);n+=1;turn+=1;payload=None
                try:
                    payload,usage=await self.provider.propose(obs)
                    self.recorder.record('model_reply',{'payload':payload,'usage':usage})
                    self.budget.usage(usage)
                    p=NoSearch().select([ActionValidator().check(payload,obs,self.outputs)])
                    if p.action not in obs['allowed_actions']:raise ValueError('action not allowed; workspace already checked')
                    if p.action=='done' and not next((x.get('artifact_exists') for x in reversed(history) if 'artifact_exists' in x),False):
                        raise ValueError('no successful CAD artifact; use run_freecad')
                except (ValueError,TypeError,KeyError,SyntaxError) as e:
                    feedback={'status':'rejected','error':str(e)}
                else:
                    if p.action=='done':
                        self.recorder.step(payload,{'status':'done'});status='done';break
                    last_code=p.code
                    try:feedback=await self.executor.execute(p)
                    except TimeoutError:feedback={'status':'timeout'}
                    except Exception as e:feedback={'status':'execution_error','error':type(e).__name__}
                history.append(feedback);self.recorder.record('feedback',feedback);self.recorder.step(payload,feedback)
        except TimeoutError:
            status='trial_deadline'
        except BaseException as e:
            status='runtime_error';self.recorder.record('fatal',{'type':type(e).__name__,'message':str(e)});raise
        finally:
            self.recorder.record('terminal',dict(status=status,decisions=n,cad_runs=self.budget.cad,tokens=self.budget.tokens))
        return status

class ClaudeAgent(RecoveryAgent):
    @staticmethod
    def name():return 'geotree-enhanced-l-claude'

    async def run(self,instruction,environment,context) -> None:
        status='error'
        self.budget.end=time.time()+AGENT_SEC-MARGIN_SEC  # official limit covers agent time, not image build
        try:
            frozen=Path(os.environ['E06_PUBLIC']).read_bytes()
            if hashlib.sha256(frozen).hexdigest()!=os.environ['E06_PUBLIC_SHA'] or instruction.strip()!=frozen.decode().strip():
                raise ValueError('task_instruction_mismatch')
            text=frozen.decode().strip()
            p=self.logs_dir/'public-instruction.md';p.write_text(text,encoding='utf-8')
            await self.budget.bound(lambda:environment.upload_file(p,'/opt/geotree-k/instruction.md'),8)
            r=await self.budget.bound(lambda:environment.exec('chown root:root /opt/geotree-k/instruction.md && chmod 444 /opt/geotree-k/instruction.md',timeout_sec=5),7)
            if r.return_code:raise RuntimeError('public_instruction_install')
            base=UncappedExecutor(environment,self.logs_dir,self.budget,DEFAULT_OUTPUTS)
            workspace=await base.execute(type('WorkspaceCheck',(),{'action':'check_workspace'})())
            atomic(self.logs_dir/'workspace-init.json',workspace)
            if workspace.get('exit_status')!=0:raise RuntimeError('workspace_init')
            ex=ArtifactFeedback(base,environment,self.budget,DEFAULT_OUTPUTS)
            if self.enabled:ex=EnhancedFeedback(ex,environment,self.logs_dir,self.budget,hashlib.sha256(text.encode()).hexdigest(),DEFAULT_OUTPUTS)
            runtime=ClaudeRuntime(DeadlineMailbox(self.root,self.budget),ex,FeedbackRecorder(self.logs_dir),self.budget)
            status=await runtime.run(text)
        finally:
            if context is not None:
                context.metadata={**(context.metadata or {}),'geotree_terminal':status,'geotree_cad_runs':self.budget.cad}
            checks=self.logs_dir/'verification.jsonl'
            rows=[json.loads(line) for line in checks.read_text().splitlines()] if checks.exists() else []
            atomic(self.logs_dir/'enhancement-cost.json',dict(observer_calls=len(rows),observer_wall_sec=sum(x['wall_sec'] for x in rows),
                additional_model_calls=0,additional_model_tokens=0,repair_calls=0))
            atomic(self.root/'terminal.json',{'status':status})
