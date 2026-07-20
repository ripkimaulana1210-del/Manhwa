"""
core/device.py

Detects the best available compute device (CUDA / MPS / CPU) and exposes
dtype helpers and a GPU information reporter used by the settings page.
"""
from __future__ import annotations

import platform
from dataclasses import dataclass


@dataclass
class GPUInfo:
    available: bool
    device: str          # "cuda" | "mps" | "cpu"
    name: str = ""
    memory_total_gb: float = 0.0
    memory_free_gb: float = 0.0
    cuda_version: str = ""
    driver_version: str = ""


def detect_device(preferred: str = "auto") -> str:
    """Return the torch device string to use."""
    if preferred and preferred != "auto":
        return preferred
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return "mps"
    except Exception:
        pass
    return "cpu"


def resolve_dtype(use_fp16: bool, device: str) -> str:
    if device == "cpu":
        return "fp32"
    return "fp16" if use_fp16 else "fp32"


def get_gpu_info() -> GPUInfo:
    """Report GPU details if available; gracefully degrade on CPU / errors."""
    device = detect_device()
    info = GPUInfo(available=(device != "cpu"), device=device)
    try:
        import torch
        if torch.cuda.is_available():
            idx = torch.cuda.current_device()
            props = torch.cuda.get_device_properties(idx)
            info.name = props.name
            info.memory_total_gb = props.total_memory / (1024 ** 3)
            mem = torch.cuda.mem_get_info(idx)
            info.memory_free_gb = mem[0] / (1024 ** 3)
            info.cuda_version = torch.version.cuda or ""
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            info.name = "Apple Silicon MPS"
    except Exception as e:  # pragma: no cover - environment dependent
        info.name = f"detection error: {e}"
    info.driver_version = platform.platform()
    return info
