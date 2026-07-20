"""
services/lora_service.py

Manage LoRA installation, listing, enabling, and weight application for
SDXL-family pipelines. LoRAs are applied via the pipeline's
load_lora_weights / add_adapter API.
"""
from __future__ import annotations

import json
from pathlib import Path

from core.config import settings
from core.logging import get_logger
from utils.files import install_lora as _install

logger = get_logger("lora")

_STATE_FILE = settings.lora_dir / "state.json"


def _read_state() -> dict:
    if _STATE_FILE.exists():
        try:
            return json.loads(_STATE_FILE.read_text())
        except Exception:
            return {}
    return {}


def _write_state(state: dict) -> None:
    _STATE_FILE.write_text(json.dumps(state, indent=2))


def list_loras() -> list[dict]:
    state = _read_state()
    out = []
    for path in sorted(settings.lora_dir.glob("*.safetensors")):
        name = path.stem
        s = state.get(name, {})
        out.append({
            "name": name,
            "size_mb": round(path.stat().st_size / (1024 ** 2), 1),
            "enabled": s.get("enabled", False),
            "weight": s.get("weight", 0.8),
        })
    return out


def install_lora_file(src_path: Path, name: str) -> dict:
    dest = _install(src_path, name)
    state = _read_state()
    state[dest.stem] = {"enabled": True, "weight": 0.8}
    _write_state(state)
    return {"name": dest.stem, "size_mb": round(dest.stat().st_size / (1024 ** 2), 1),
            "enabled": True, "weight": 0.8}


def set_lora(name: str, enabled: bool, weight: float) -> dict:
    state = _read_state()
    state[name] = {"enabled": enabled, "weight": weight}
    _write_state(state)
    return {"name": name, "enabled": enabled, "weight": weight}


def apply_loras(pipeline, loras: list[dict]):
    """
    Load enabled LoRAs into the pipeline. For diffusers SDXL pipelines we
    register each as a weighted adapter. Caller should call
    `pipeline.set_adapters(...)` then fuse/set weights.
    """
    enabled = [l for l in loras if l.get("enabled", True)]
    if not enabled:
        return
    adapter_names, adapter_weights = [], []
    for l in enabled:
        path = settings.lora_dir / f"{l['name']}.safetensors"
        if not path.exists():
            logger.warning("LoRA %s not found, skipping", l["name"])
            continue
        adapter_name = f"lora_{l['name']}"
        try:
            pipeline.load_lora_weights(path, adapter_name=adapter_name)
            adapter_names.append(adapter_name)
            adapter_weights.append(float(l.get("weight", 0.8)))
        except Exception as e:
            logger.warning("Failed to load LoRA %s: %s", l["name"], e)
    if adapter_names:
        pipeline.set_adapters(adapter_names, adapter_weights=adapter_weights)
