"""Optional Pro-CAD-inspired text perturbation and clarification workflow.

The caller owns model invocation and the reference description. No benchmark
reference data is read here. Each model response is checked before use.
"""
import hashlib
import json
import re
import itertools


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def numeric_values(text):
    words=['zero','one','two','three','four','five','six','seven','eight','nine','ten',
           'eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen','twenty']
    values=set(re.findall(r'(?<![\w.])-?\d+(?:\.\d+)?',text))
    values.update(str(i) for i,word in enumerate(words) if re.search(r'\b'+word+r'\b',text,re.I))
    return values


def _str(value, name, limit=24000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError('invalid ' + name)
    return value.strip()


def _object(value, keys):
    if isinstance(value, str):
        value = json.loads(value)
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError('invalid response fields')
    return value


def perturb(original, call, kind='underspec', count=1):
    """Apply localized edits proposed by the model, retaining an audit trail."""
    original = _str(original, 'original')
    if kind not in ('underspec', 'conflict', 'fuzzy') or type(count) is not int or not 1 <= count <= 3:
        raise ValueError('invalid perturbation configuration')
    request = {'task': original, 'type': kind, 'count': count}
    prompt = ('Propose exactly count local edits to this CAD specification. '
              'underspec removes a critical dimension, count, angle or position; conflict adds an incompatible '
              'value for the same feature; fuzzy replaces nonstandard operation terminology with a phrase that '
              'has multiple plausible CAD interpretations while preserving all dimensions and geometry facts. '
              'Preserve all other requirements and do not mark the text as ambiguous. '
              'Never perturb normal direction. Return JSON only: {"edits":[{"before":"exact unique substring",'
              '"after":"replacement", "question":"reference question", "answer":"answer from original"}]}. '
              'Each before must be a unique nonempty substring. Do not change unrelated information.\n'+json.dumps(request, ensure_ascii=False))
    response = _object(call('perturb', prompt), ('edits',))
    edits = response['edits']
    if not isinstance(edits, list) or len(edits) != count:
        raise ValueError('incorrect edit count')
    text = original
    checked = []
    for edit in edits:
        edit = _object(edit, ('before', 'after', 'question', 'answer'))
        before = _str(edit['before'], 'before', 4000)
        after = edit['after']
        if not isinstance(after, str) or len(after) > 4000 or after == before or text.count(before) != 1:
            raise ValueError('edit must replace a unique substring')
        question = _str(edit['question'], 'question', 1000)
        answer = _str(edit['answer'], 'answer', 1000)
        if answer not in original:
            raise ValueError('reference answer must occur in original')
        if kind == 'underspec' and answer in after:
            raise ValueError('missing answer remains in replacement')
        if kind == 'fuzzy' and numeric_values(before) != numeric_values(after):
            raise ValueError('fuzzy terminology edits must preserve all numeric values')
        if kind == 'conflict':
            if answer not in text.replace(before,after,1) or not (numeric_values(after)-numeric_values(before)):
                raise ValueError('conflict must retain original answer and add a different numeric value')
        text = text.replace(before, after, 1)
        checked.append({'before':before, 'after':after, 'question':question, 'answer':answer})
    audit = _object(call('perturb_audit', 'Audit the following CAD perturbation against the original. Verify exactly the requested number and type of changes, that all other requirements are preserved, and that each reference answer is correct according to the ORIGINAL text. The perturbed text is deliberately defective: for underspec the removed value should not be recoverable from it, and for conflict it should state two incompatible values with no way to tell which is right. That defect is the goal and is never a reason to fail. For fuzzy, only terminology becomes vague. Return JSON exactly {"pass":bool,"reason":"..."}.\n'+json.dumps({'original':original,'perturbed':text,'kind':kind,'edits':checked},ensure_ascii=False)),('pass','reason'))
    if type(audit['pass']) is not bool or not isinstance(audit['reason'],str):raise ValueError('invalid perturbation audit')
    if not audit['pass']:raise ValueError('perturbation audit failed')
    return {'original_sha256':digest(original), 'perturbed':text, 'perturbed_sha256':digest(text),
            'kind':kind, 'count':count, 'edits':checked, 'audit':audit, 'review_status':'model_audited'}


NOT_SPECIFIED = 'Not specified in the original requirements.'
TOO_BROAD = 'Please ask about one specific feature or parameter.'
_BROAD = re.compile(r'\b(?:all|every|complete|entire|full)\s+(?:of\s+the\s+|the\s+)?(?:original\s+)?'
                    r'(?:parameters|dimensions|specification|description|prompt)\b|全部(?:参数|尺寸|描述)|完整(?:原题|描述|规格)', re.I)


def _is_chinese(question):
    """A Chinese question may contain units, axis names, thread sizes or parameter names.

    Only reject text with no Chinese at all, or with a run of English words (an English sentence).
    """
    return bool(re.search(r'[一-鿿]', question)) and not re.search(r'\b[A-Za-z]{2,}\b[ ,]+\b[A-Za-z]{2,}\b', question)


def _verdict(value, name):
    value = _object(value, ('pass', 'reason'))
    if type(value['pass']) is not bool or not isinstance(value['reason'], str):
        raise ValueError('invalid ' + name)
    return value


def _simulated_answer(question, original, call):
    """Answer ONE question with a verified quote from the original.

    A reply that fails any check is never forwarded. One retry is allowed, then the
    question is left unanswered. Returns (answer, rejection_reasons).
    """
    rejected = []
    for _ in range(2):
        prompt = ('You are the customer who wrote the CAD specification below. An engineer received a damaged copy and asks you '
                  'one question. Answer exactly that question from your specification. The engineer may say a value is missing '
                  'or conflicting; that refers to their copy, so look it up in yours, including the parameter list. '
                  'The answer must be the shortest exact contiguous quote from the specification that answers the question; '
                  'do not paraphrase or disclose any unasked detail. Only if your specification really does not state it, '
                  'set answer and evidence to empty strings. The evidence field is an exact substring of the specification that contains the answer. '
                  'Return JSON exactly {"answer":"...","evidence":"exact substring of the specification"}.\n'
                  '<specification>\n' + original + '\n</specification>\n<question>\n' + question + '\n</question>')
        if rejected:
            prompt += '\nYour previous reply was rejected: ' + rejected[-1] + '. Quote less and copy characters exactly.'
        reply = _object(call('user', prompt), ('answer', 'evidence'))
        answer, evidence = reply['answer'], reply['evidence']
        if not isinstance(answer, str) or not isinstance(evidence, str) or len(answer) > 1000 or len(evidence) > 2000:
            rejected.append('invalid answer fields'); continue
        answer = answer.strip()
        if not answer and not evidence.strip():
            return NOT_SPECIFIED, rejected
        if not answer or evidence not in original or answer not in evidence:
            rejected.append('answer must be a contiguous quote from the original'); continue
        audit = _verdict(call('answer_audit', 'Determine whether the answer reveals ONLY information requested in the single question and is supported by the original. A short parameter name next to its value is acceptable. Return JSON exactly {"pass":bool,"reason":"..."}.\n' + json.dumps({'original': original, 'question': question, 'answer': answer}, ensure_ascii=False)), 'answer audit')
        if audit['pass']:
            return answer, rejected
        rejected.append('audit: ' + audit['reason'][:300])
    return NOT_SPECIFIED, rejected


def scan_parameters(text):
    """Cheap checks on the agent's own input: names used without a value, or given several values."""
    values = {}
    for name, value in re.findall(r'^\s*-\s*([A-Za-z][A-Za-z0-9_]*)\s*=\s*([^\n(]+)', text, re.M):
        values.setdefault(name, set()).add(value.strip())
    if not values:
        return {'used_without_value': [], 'given_several_values': []}
    used = set(re.findall(r'\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b', text))
    return {'used_without_value': sorted(used - set(values)),
            'given_several_values': sorted(name for name, found in values.items() if len(found) > 1)}


def _finish(ambiguous, history, rounds, withheld, call):
    """Build the ready result. Unanswered questions are recorded but never block modeling."""
    unanswered = [item['question'] for item in history if item.get('answer') in (NOT_SPECIFIED, TOO_BROAD)]
    result = {'status':'ready','description':ambiguous,'history':history,'rounds':rounds,'withheld':withheld,
              'not_specified_questions':unanswered}
    # With no real answer there is nothing to rewrite.
    if len(unanswered) < len(history):
        source = {'description':ambiguous,'history':history}
        rewrite = _object(call('rewrite','Produce the corrected CAD description using ONLY the given description and question-answer pairs. Make the smallest possible edits, preserve all other requirements, and never invent details. Where an answer resolves two conflicting statements, remove the wrong one. Return JSON exactly {"description":"..."}.\n'+json.dumps(source,ensure_ascii=False)),('description',))
        corrected = _str(rewrite['description'],'corrected description')
        audit = _verdict(call('rewrite_audit','Check that the corrected CAD description changes only what the answers resolve, preserves all unrelated requirements, and introduces no new facts. Return JSON exactly {"pass":bool,"reason":"..."}.\n'+json.dumps(source|{'corrected':corrected},ensure_ascii=False)),'rewrite audit')
        result['rewrite_audit'] = audit
        # A rejected rewrite is dropped; modeling then uses the input text plus the Q&A pairs.
        if audit['pass']:result['corrected_description'] = corrected
    return result


def clarify(ambiguous, original, call, max_rounds=None, simulate_user=True, initial_history=None, start_round=0, prioritize_overall=False):
    """Separate questioner from reference-bearing simulated user; never forward an unverified answer."""
    ambiguous = _str(ambiguous, 'ambiguous'); original = _str(original, 'original')
    if max_rounds is not None and (type(max_rounds) is not int or max_rounds < 1):
        raise ValueError('invalid round limit')
    if type(simulate_user) is not bool:
        raise ValueError('invalid user simulation setting')
    history = list(initial_history or [])
    if type(start_round) is not int or start_round < 0 or (max_rounds is not None and start_round > max_rounds):
        raise ValueError('invalid starting round')
    withheld = []
    for turn in itertools.count(start_round):
        public = {'description':ambiguous, 'history':history, 'automatic_scan':scan_parameters(ambiguous)}
        prompt = ('You are GeoTree CAD clarifier. Before modeling, check the specification for (1) a parameter or geometric '
                  'constraint that is needed to build the part but is missing, and (2) two statements that give the same '
                  'parameter or feature incompatible values. Go through every parameter name used in the descriptive sentences '
                  'and confirm it has exactly one value; compare numbers written in sentences against the parameter list. '
                  'automatic_scan is a mechanical text check of the description: verify each name it lists, and ask about it '
                  'unless history already resolves it or its value truly follows from other given values. It can miss problems. '
                  'Ask ONLY about a value that is truly missing or contradictory AND cannot be determined from the other data. '
                  'Do not ask about anything you can settle yourself: values that follow from arithmetic, symmetry, centering or '
                  'mirroring (for example a cutout offset equal to minus half its height when its counterpart is centered), the choice '
                  'of global axes or sketch planes, cut directions implied by the face a feature starts on, or usual CAD conventions. '
                  'Never assume or invent a missing dimension, count, position, topology or other critical geometry. '
                  'Ask only about essential missing or conflicting geometric constraints, including shape and topology. '
                  'Write every question in concise, natural Simplified Chinese; units, axis names and parameter names may stay as they are. Each question is about one feature or parameter, at most three in this round; '
                  'never request the complete original description or all parameters. Do not repeat a question already in history; '
                  'If an answer says it is not specified, do not ask about it again; the modeler will settle that detail. '
                  'Set ready=true as soon as no real problem remains. Return JSON exactly {"ready":bool,"questions":[strings]}. '
                  'If ready is true questions must be empty. Never invent answers.\n'+json.dumps(public,ensure_ascii=False))
        if prioritize_overall:
            prompt += ('\nFor an open-ended modeling request, ask first about the overall size, such as length, width and height, '
                       'and the basic form if essential. Avoid asking for detailed feature dimensions before the overall size. '
                       'Only ask dimensions that are meaningful for the described object and not already given.')
        decision = None
        for language_attempt in range(3):
            candidate = _object(call('clarify', prompt + ('\n请只用简洁的中文提问，不要使用英文句子。' if language_attempt else '')), ('ready','questions'))
            qs = candidate.get('questions')
            if isinstance(qs, list) and all(isinstance(q, str) and _is_chinese(q) for q in qs):
                decision = candidate
                break
        if decision is None:
            raise ValueError('澄清问题未能生成中文，请重试')
        ready, questions = decision['ready'], decision['questions']
        if type(ready) is not bool or not isinstance(questions,list):
            raise ValueError('invalid clarification decision')
        questions = [_str(q, 'question', 1000) for q in questions][:3]
        if ready:
            if questions:raise ValueError('ready with questions')
            return _finish(ambiguous, history, turn, withheld, call)
        if not questions:raise ValueError('unready without questions')
        if max_rounds is not None and turn >= max_rounds:
            return {'status':'round_limit','description':ambiguous,'history':history,'unanswered_questions':questions,'rounds':turn,'withheld':withheld}
        if not simulate_user:
            return {'status':'awaiting_user','description':ambiguous,'history':history,
                    'unanswered_questions':questions,'rounds':turn+1}
        obtained = 0
        for question in questions:
            if _BROAD.search(question):
                answer, rejected = TOO_BROAD, ['broad request for the reference description']
            else:
                answer, rejected = _simulated_answer(question, original, call)
            if rejected:withheld.append({'question':question,'reasons':rejected,'final':answer})
            history.append({'question':question,'answer':answer})
            obtained += answer not in (NOT_SPECIFIED, TOO_BROAD)
        if not obtained:
            # The user has nothing more to give: proceed to modeling instead of asking on.
            return _finish(ambiguous, history, turn + 1, withheld, call)
    raise AssertionError('unreachable')

def instruction_for_build(result):
    """Preserve the input and all answered questions without exposing the reference."""
    text = result.get('corrected_description') or result['description']
    if result['history']:
        text += '\n\nClarifications provided by the user (these answers resolve and supersede conflicting earlier statements for the specific questions):\n' + '\n'.join(
            'Q: '+item['question']+'\nA: '+item['answer'] for item in result['history'])
    return text
