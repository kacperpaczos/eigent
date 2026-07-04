import logging
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

logger = logging.getLogger("config_controller")

router = APIRouter()

_ENV_PATH = Path(os.path.expanduser("~/.eigent/.env"))
_BLOCK_START = "# === MCP INTEGRATION ENV START ==="
_BLOCK_END = "# === MCP INTEGRATION ENV END ==="
_KEY_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]{0,127}$")


def _read_lines() -> list[str]:
    if _ENV_PATH.exists():
        return _ENV_PATH.read_text(encoding="utf-8").splitlines()
    return []


def _write_lines(lines: list[str]) -> None:
    _ENV_PATH.parent.mkdir(parents=True, exist_ok=True)
    _ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _ENV_PATH.chmod(0o600)


def _update_block(lines: list[str], key: str, value: str) -> list[str]:
    try:
        start = lines.index(_BLOCK_START)
        end = lines.index(_BLOCK_END)
    except ValueError:
        lines = [*lines, _BLOCK_START, _BLOCK_END]
        start = len(lines) - 2
        end = len(lines) - 1

    block = lines[start + 1 : end]
    updated = False
    for i, line in enumerate(block):
        if line.startswith(f"{key}="):
            block[i] = f"{key}={value}"
            updated = True
            break
    if not updated:
        block.append(f"{key}={value}")

    return [*lines[:start + 1], *block, *lines[end:]]


def _remove_from_block(lines: list[str], key: str) -> list[str]:
    try:
        start = lines.index(_BLOCK_START)
        end = lines.index(_BLOCK_END)
    except ValueError:
        return lines
    block = [l for l in lines[start + 1 : end] if not l.startswith(f"{key}=")]
    return [*lines[:start + 1], *block, *lines[end:]]


class EnvWriteRequest(BaseModel):
    key: str
    value: str


class EnvRemoveRequest(BaseModel):
    key: str


@router.post("/config/env")
async def write_env_var(body: EnvWriteRequest) -> dict:
    """Write a key=value pair to ~/.eigent/.env (MCP block). Reloads dotenv in-process."""
    if not _KEY_PATTERN.fullmatch(body.key):
        raise HTTPException(status_code=400, detail=f"Invalid env key: {body.key!r}")
    lines = _update_block(_read_lines(), body.key, body.value)
    _write_lines(lines)
    load_dotenv(str(_ENV_PATH), override=True)
    os.environ[body.key] = body.value
    logger.info("env-write: set %s", body.key)
    return {"ok": True, "key": body.key}


@router.delete("/config/env/{key}")
async def remove_env_var(key: str) -> dict:
    """Remove a key from ~/.eigent/.env MCP block."""
    if not _KEY_PATTERN.fullmatch(key):
        raise HTTPException(status_code=400, detail=f"Invalid env key: {key!r}")
    lines = _remove_from_block(_read_lines(), key)
    _write_lines(lines)
    os.environ.pop(key, None)
    logger.info("env-remove: removed %s", key)
    return {"ok": True, "key": key}


@router.get("/config/env/{key}")
async def read_env_var(key: str) -> dict:
    """Read a key from ~/.eigent/.env."""
    if not _KEY_PATTERN.fullmatch(key):
        raise HTTPException(status_code=400, detail=f"Invalid env key: {key!r}")
    load_dotenv(str(_ENV_PATH))
    value = os.environ.get(key)
    if value is None:
        raise HTTPException(status_code=404, detail=f"Key {key!r} not found")
    return {"key": key, "value": value}
