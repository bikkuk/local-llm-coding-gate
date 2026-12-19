"""Shared helpers for both tests: model config and the Claude Code environment.

Models live in models.json next to this file (copy models.example.json). Each entry:
  "name": {"base_url": "...", "model": "...", "api_key_env": "ENV_VAR_NAME" (optional), "effort": "high" (optional)}
"""
import json, os, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))


def load_models():
    path = os.path.join(ROOT, "models.json")
    if not os.path.exists(path):
        raise SystemExit("No models.json: copy models.example.json to models.json and edit it.")
    return json.load(open(path, encoding="utf-8"))


def claude_bin():
    exe = os.environ.get("CLAUDE_BIN") or shutil.which("claude")
    if not exe:
        raise SystemExit("Claude Code not found: install it or set CLAUDE_BIN.")
    return exe


def claude_env(cfg, extra_path=None):
    """Environment that points Claude Code at a local endpoint, with nothing of the user's own config leaking in."""
    tag = cfg["model"]
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC", "CLAUDE"))}
    key = os.environ.get(cfg["api_key_env"], "") if cfg.get("api_key_env") else "local"
    env.update(ANTHROPIC_BASE_URL=cfg["base_url"], ANTHROPIC_API_KEY=key or "local", ANTHROPIC_MODEL=tag,
               ANTHROPIC_DEFAULT_HAIKU_MODEL=tag, ANTHROPIC_DEFAULT_SONNET_MODEL=tag,
               ANTHROPIC_DEFAULT_OPUS_MODEL=tag, ANTHROPIC_SMALL_FAST_MODEL=tag,
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_TELEMETRY="1", API_TIMEOUT_MS="1800000")
    if extra_path:
        env["PATH"] = extra_path + os.pathsep + os.environ["PATH"]
    return env


def effort_args(cfg):
    return ["--effort", cfg["effort"]] if cfg.get("effort") else []
