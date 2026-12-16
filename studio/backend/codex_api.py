"""Codex API-key transport and per-user encrypted key storage for Windows."""
import json
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from openai import OpenAI

from .core import ROOT

MODEL = "gpt-6.2-sol"
EFFORT = "high"
KEY_FILE = Path(os.getenv("GEOTREE_STUDIO_CODEX_KEY_FILE", str(ROOT / ".geotree/studio/codex-api-key.fernet")))
FERNET_KEY_FILE = KEY_FILE.with_suffix(KEY_FILE.suffix + ".key")
BASE_URL_FILE = KEY_FILE.with_name("codex-api-base-url.json")
ACTION_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["request_id", "action", "code", "reason"],
    "properties": {key: {"type": "string"} for key in ("request_id", "action", "code", "reason")},
}


def _fernet(create=False):
    if not FERNET_KEY_FILE.is_file():
        if not create:
            raise RuntimeError("Codex API key encryption key is missing")
        FERNET_KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(str(FERNET_KEY_FILE), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(Fernet.generate_key())
    if os.name != "nt":
        FERNET_KEY_FILE.chmod(0o600)
    return Fernet(FERNET_KEY_FILE.read_bytes())


def _validated_base_url(base_url):
    if base_url is None or not str(base_url).strip():
        return None
    from urllib.parse import urlparse
    value = str(base_url).strip().rstrip("/")
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Base URL must be an HTTPS endpoint without embedded credentials")
    return value


def save_key(key: str, base_url=None) -> None:
    key = key.strip()
    if not key or len(key) > 1024 or any(char.isspace() for char in key):
        raise ValueError("请输入有效的 Codex API key")
    normalized = _validated_base_url(base_url)
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = KEY_FILE.with_suffix(KEY_FILE.suffix + ".tmp")
    temporary.write_bytes(_fernet(create=True).encrypt(key.encode("utf-8")))
    if os.name != "nt":
        temporary.chmod(0o600)
    temporary.replace(KEY_FILE)
    if os.name != "nt":
        KEY_FILE.chmod(0o600)
    if normalized:
        BASE_URL_FILE.write_text(json.dumps({"base_url": normalized}), encoding="utf-8")
        if os.name != "nt":
            BASE_URL_FILE.chmod(0o600)


def configured() -> bool:
    return KEY_FILE.is_file() or bool(os.getenv("CODEX_API_KEY") or os.getenv("OPENAI_API_KEY"))


def _key() -> str:
    env_key = os.getenv("CODEX_API_KEY") or os.getenv("OPENAI_API_KEY")
    if env_key:
        return env_key
    if not KEY_FILE.is_file():
        raise RuntimeError("Codex API key is not configured")
    try:
        return _fernet().decrypt(KEY_FILE.read_bytes()).decode("utf-8")
    except InvalidToken as exc:
        raise RuntimeError("Codex API key could not be decrypted") from exc


def _base_url():
    if os.getenv("CODEX_API_BASE_URL"):
        return _validated_base_url(os.environ["CODEX_API_BASE_URL"])
    if BASE_URL_FILE.is_file():
        return _validated_base_url(json.loads(BASE_URL_FILE.read_text(encoding="utf-8"))["base_url"])
    return "https://api.openai.com/v1"


def call(prompt: str, *, schema=None, base_url=None, model=MODEL, effort=EFFORT):
    client = OpenAI(
        api_key=_key(),
        base_url=base_url or _base_url(),
        max_retries=0,
        timeout=540,
    )
    response = client.responses.create(
        model=model,
        reasoning={"effort": effort},
        input=prompt,
        text={"format": {"type": "json_schema", "name": "cad_action", "strict": True, "schema": schema or ACTION_SCHEMA}},
        max_output_tokens=12000,
    )
    text = response.output_text
    usage = response.usage.model_dump() if response.usage else {}
    return json.loads(text), usage, getattr(response, "model", model) + "/" + effort
