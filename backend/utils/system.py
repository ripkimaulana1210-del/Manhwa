"""
utils/system.py

System & GPU reporting for the settings/info endpoints.
"""
from __future__ import annotations

import os
import platform
import sys

from core.device import get_gpu_info


def system_info() -> dict:
    gpu = get_gpu_info()
    return {
        "platform": platform.platform(),
        "python_version": sys.version.split()[0],
        "cpu_count": os.cpu_count(),
        "gpu": {
            "available": gpu.available,
            "device": gpu.device,
            "name": gpu.name,
            "memory_total_gb": round(gpu.memory_total_gb, 2),
            "memory_free_gb": round(gpu.memory_free_gb, 2),
            "cuda_version": gpu.cuda_version,
        },
        "torch_available": _torch_version(),
    }


def _torch_version() -> str:
    try:
        import torch
        return torch.__version__
    except Exception:
        return "not installed"
