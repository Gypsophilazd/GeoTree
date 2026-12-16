"""Shared structured calls for Codex subscription and API-key auth."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import codex_api

MODEL = "gpt-6.2-sol"
EFFORT = "high"
PERTURB_MODEL = "gpt-6.1-sol"
PERTURB_EFFORT = "low"
# Text stages (perturb / clarify / simulated user) can also run on the Claude Code subscription.
CLAUDE_MODEL = os.getenv("GEOTREE_AMBIGUITY_CLAUDE_MODEL", "claude-sonnet-5-5")
CLAUDE_EFFORT = os.getenv("GEOTREE_AMBIGUITY_CLAUDE_EFFORT", "medium")

def _windows_path(path):
    """Convert standard WSL drive paths without relying on the wslpath process."""
    value = str(path)
    match = re.fullmatch(r'/mnt/([a-zA-Z])(?:/(.*))?', value)
    if match:
        return match.group(1).upper() + ':\\' + (match.group(2) or '').replace('/', '\\')
    result = subprocess.run(['wslpath', '-w', value], capture_output=True, text=True)
    if result.returncode or not result.stdout.strip():
        raise RuntimeError('无法将临时文件路径转换为 Windows 路径，请检查 WSL 磁盘挂载。')
    return result.stdout.strip()
SCHEMAS = {
    "action": codex_api.ACTION_SCHEMA,
    "perturb": {"type": "object", "additionalProperties": False, "required": ["edits"], "properties": {
        "edits": {"type": "array", "items": {"type": "object", "additionalProperties": False,
            "required": ["before", "after", "question", "answer"], "properties": {
                key: {"type": "string"} for key in ("before", "after", "question", "answer")}}}}},
    "perturb_audit": {"type": "object", "additionalProperties": False, "required": ["pass", "reason"],
        "properties": {"pass": {"type": "boolean"}, "reason": {"type": "string"}}},
    "clarify": {"type": "object", "additionalProperties": False, "required": ["ready", "questions"],
        "properties": {"ready": {"type": "boolean"}, "questions": {"type": "array", "items": {"type": "string"}}}},
    "user": {"type": "object", "additionalProperties": False, "required": ["answer", "evidence"],
        "properties": {"answer": {"type": "string"}, "evidence": {"type": "string"}}},
    "answer_audit": {"type": "object", "additionalProperties": False, "required": ["pass", "reason"],
        "properties": {"pass": {"type": "boolean"}, "reason": {"type": "string"}}},
    "rewrite": {"type": "object", "additionalProperties": False, "required": ["description"],
        "properties": {"description": {"type": "string"}}},
    "rewrite_audit": {"type": "object", "additionalProperties": False, "required": ["pass", "reason"],
        "properties": {"pass": {"type": "boolean"}, "reason": {"type": "string"}}},
}


def _claude(stage, prompt):
    """One tool-less `claude -p` call with a fresh context, so no stage can see another's input."""
    bridge = str(Path(__file__).resolve().parents[2] / "bridge" / "windows")
    if bridge not in sys.path:
        sys.path.insert(0, bridge)
    from claude_job_relay import auth_status, model_env, subscription_ready
    from claude_studio_bridge import LEAN_FLAGS, executable

    if os.name != "nt":
        # If the Windows drive was remounted while the server ran, its working directory is
        # stale and every Windows program started from it exits with code 1.
        os.chdir(Path(__file__).resolve().parents[2])
    exe = executable()
    if not exe and os.name != "nt":
        # The Studio backend runs in WSL; use the Windows install through WSL interop.
        found = sorted(Path("/mnt/c/Users").glob(
            "*/AppData/Local/Microsoft/WinGet/Packages/Anthropic.ClaudeCode_*/claude.exe"))
        exe = str(found[0]) if found else None
    if not exe:
        raise RuntimeError("Claude Code is not installed or not found")
    if not subscription_ready(exe):
        # Only non-secret status fields are included.
        raise RuntimeError(f"Claude Code subscription login required (status {auth_status(exe)})")
    schema = {key: SCHEMAS[stage][key] for key in ("type", "additionalProperties", "required", "properties")}
    command = [exe, "-p", "--output-format", "json", "--json-schema", json.dumps(schema, separators=(",", ":")),
               "--model", CLAUDE_MODEL, "--effort", CLAUDE_EFFORT, "--tools", "", "--disallowedTools", "mcp__*",
               "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
               "--permission-prompts", "none", *LEAN_FLAGS]
    env = model_env()
    if os.name != "nt":
        # Linux variables reach a Windows program only when listed in WSLENV.
        env["WSLENV"] = ":".join(key for key in env if key.startswith("CLAUDE_CODE_"))
    # A Windows exe started from WSL needs a working directory on a Windows drive.
    scratch = None
    if os.name != "nt":
        scratch = Path(__file__).resolve().parents[2] / ".geotree" / "tmp"
        scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="geotree-claude-stage-", dir=scratch) as directory:
        result = subprocess.run(command, input=prompt, text=True, encoding="utf-8", capture_output=True,
                                cwd=directory, env=env, timeout=540,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    try:
        reply = json.loads(result.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"Claude call failed (exit {result.returncode}): {result.stderr[-500:]}")
    if result.returncode or reply.get("is_error") or not isinstance(reply.get("structured_output"), dict):
        raise RuntimeError("Claude call failed: " + str(reply.get("result"))[:500])
    raw = reply.get("usage") or {}
    cached = int(raw.get("cache_read_input_tokens") or 0)
    usage = {"input_tokens": int(raw.get("input_tokens") or 0) + cached + int(raw.get("cache_creation_input_tokens") or 0),
             "cached_input_tokens": cached, "output_tokens": int(raw.get("output_tokens") or 0)}
    return reply["structured_output"], usage, CLAUDE_MODEL + "/" + CLAUDE_EFFORT


def _deepseek(stage, prompt):
    """Text stages on the DeepSeek key saved in Studio. DeepSeek gets no schema flag, so ask for it in text."""
    from . import deepseek

    shape = {key: SCHEMAS[stage][key] for key in ("required", "properties")}
    request = (prompt + "\n\nReply with one raw JSON object only, without markdown fences or explanation. "
               "It must have exactly these fields: " + json.dumps(shape, separators=(",", ":")))
    for attempt in range(2):
        try:
            response, raw, model = deepseek.call(request, lambda *_: None)
            break
        except json.JSONDecodeError:
            if attempt:
                raise RuntimeError("DeepSeek did not return valid JSON: " + stage)
    usage = {"input_tokens": int(raw.get("input_tokens") or 0),
             "cached_input_tokens": int((raw.get("input_tokens_details") or {}).get("cached_tokens") or 0),
             "output_tokens": int(raw.get("output_tokens") or 0)}
    return response, usage, model


def call(provider, stage, prompt):
    if stage not in SCHEMAS:
        raise ValueError("unknown model call stage")
    if provider == "DeepSeek Flash":
        if stage == "action":
            raise ValueError("DeepSeek is only wired for the text stages here")
        return _deepseek(stage, prompt)
    if provider == "Claude":
        if stage == "action":
            raise ValueError("Claude is only wired for the text stages")
        return _claude(stage, prompt)
    if provider == "Codex API Key":
        if stage == "action":
            return codex_api.call(prompt, schema=SCHEMAS[stage], model=MODEL, effort=EFFORT)
        return codex_api.call(prompt, schema=SCHEMAS[stage], model=PERTURB_MODEL, effort=PERTURB_EFFORT)
    if provider != "Codex":
        raise ValueError("unsupported Codex model provider")

    executable = os.getenv("GEOTREE_CODEX_EXE") or shutil.which("codex")
    if not executable or not Path(executable).is_file():
        raise RuntimeError("Codex subscription CLI is unavailable")
    windows_cli = False
    if os.name != "nt" and str(executable).startswith("/mnt/"):
        # WSL can find the Windows npm shell shim even without a Linux node binary.
        # Run its native Windows Codex executable instead; it uses the user's Windows login.
        candidates = sorted(Path(executable).parent.glob(
            "node_modules/@openai/codex/node_modules/@openai/codex-win32-*/vendor/*/bin/codex.exe"))
        if not candidates:
            raise RuntimeError("未找到 Windows Codex 程序，请检查 Codex 安装。")
        executable = str(candidates[0])
        windows_cli = True
    scratch = None
    if windows_cli:
        scratch = Path(__file__).resolve().parents[2] / ".geotree" / "tmp"
        scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="geotree-codex-stage-", dir=scratch) as directory:
        root = Path(directory)
        output = root / "response.json"
        schema_file = root / "schema.json"
        schema_file.write_text(json.dumps({"type": "object", "additionalProperties": False,
            "required": list(SCHEMAS[stage]["required"]), "properties": SCHEMAS[stage]["properties"]}), encoding="utf-8")
        def cli_path(path):
            if not windows_cli:
                return str(path)
            return _windows_path(path)
        command = [executable, "exec", "--ignore-user-config", "--ignore-rules", "--ephemeral",
                   "--skip-git-repo-check", "-s", "read-only", "-C", cli_path(directory),
                   "-m", PERTURB_MODEL, "-c", f'model_reasoning_effort="{PERTURB_EFFORT}"',
                   "-c", 'web_search="disabled"', "--output-schema", cli_path(schema_file),
                   "--json", "-o", cli_path(output), "-"]
        for flag in ("shell_tool", "unified_exec", "multi_agent", "skill_search", "apps", "plugins",
                     "remote_plugin", "in_app_browser", "shell_snapshot", "tool_search"):
            command[-1:-1] = ["--disable", flag]
        command[-1:-1] = ["--enable", "skip_host_skill_discovery", "-c", "project_doc_max_bytes=0"]
        # Match the existing Studio Codex subscription relay; avoid the CLI's
        # separate workspace-discovery route, which can fail between calls.
        for setting in ('model_provider="geotree_https"',
                        'model_providers.geotree_https.name="GeoTree HTTPS"',
                        'model_providers.geotree_https.base_url="https://chatgpt.com/backend-api/codex"',
                        'model_providers.geotree_https.wire_api="responses"',
                        'model_providers.geotree_https.requires_openai_auth=true',
                        'model_providers.geotree_https.supports_websockets=false',
                        'forced_login_method="chatgpt"'):
            command[-1:-1] = ["-c", setting]
        result = subprocess.run(command, input=prompt, text=True, encoding="utf-8", capture_output=True,
                                timeout=540, cwd=directory if windows_cli else None,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if result.returncode or not output.is_file():
            # With --json the real failure (e.g. usage limit) is an event on stdout.
            errors = []
            for line in (result.stdout or "").splitlines():
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if event.get("type") == "error":
                    errors.append(str(event.get("message", "")))
            raise RuntimeError("Codex subscription call failed: " + (errors[-1] if errors else result.stderr[-800:])[:800])
        text = output.read_text(encoding="utf-8-sig").strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        response = json.loads(text)
        usage = {}
        for line in result.stdout.splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("type") == "turn.completed":
                usage = event.get("usage", {})
        return response, usage, PERTURB_MODEL + "/" + PERTURB_EFFORT
