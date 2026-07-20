"""
config/settings.py

Loads the YAML configuration and environment overrides, exposing a single
`settings` singleton used across the backend. All paths are resolved to
absolute paths relative to the project root.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

# Project root = backend's parent (ManhwaAI/)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _resolve(path: str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else (PROJECT_ROOT / p)


@dataclass
class ModelDef:
    id: str
    name: str
    type: str
    repo: str
    default: bool = False
    supports_controlnet: bool = True
    supports_ipadapter: bool = True


@dataclass
class PresetDef:
    id: str
    name: str
    type: str


@dataclass
class UpscalerDef:
    id: str
    name: str
    scale: int


@dataclass
class ControlNetDef:
    id: str
    name: str
    type: str


@dataclass
class Settings:
    # App
    app_name: str = "ManhwaAI"
    app_version: str = "1.0.0"
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    cors_origins: list[str] = field(default_factory=lambda: ["http://localhost:3000"])

    # Paths
    models_dir: Path = field(default_factory=lambda: _resolve("models"))
    outputs_dir: Path = field(default_factory=lambda: _resolve("outputs"))
    uploads_dir: Path = field(default_factory=lambda: _resolve("uploads"))
    lora_dir: Path = field(default_factory=lambda: _resolve("models/loras"))
    controlnet_dir: Path = field(default_factory=lambda: _resolve("models/controlnet"))
    ipadapter_dir: Path = field(default_factory=lambda: _resolve("models/ipadapter"))
    gallery_db: Path = field(default_factory=lambda: _resolve("outputs/gallery.json"))

    # Engine
    engine_backend: str = "diffusers"
    comfyui_url: str = "http://127.0.0.1:8188"
    auto1111_url: str = "http://127.0.0.1:7860"
    device: str = "auto"
    use_fp16: bool = True
    use_xformers: bool = True
    enable_attention_slicing: bool = True
    enable_model_cpu_offload: bool = False
    enable_sequential_cpu_offload: bool = False
    max_workers: int = 1

    # Model registry
    models: list[ModelDef] = field(default_factory=list)
    controlnet: list[ControlNetDef] = field(default_factory=list)
    ip_adapter: list[PresetDef] = field(default_factory=list)
    upscalers: list[UpscalerDef] = field(default_factory=list)

    # Defaults
    defaults: dict[str, Any] = field(default_factory=dict)

    # UI
    ui: dict[str, Any] = field(default_factory=dict)

    # System
    system: dict[str, Any] = field(default_factory=dict)

    # HuggingFace
    hf_token: str = ""
    hf_home: Path = field(default_factory=lambda: _resolve("models/hf_cache"))

    def __post_init__(self) -> None:
        for d in (self.outputs_dir, self.uploads_dir, self.lora_dir,
                  self.controlnet_dir, self.ipadapter_dir, self.hf_home):
            d.mkdir(parents=True, exist_ok=True)
        self.gallery_db.parent.mkdir(parents=True, exist_ok=True)

    @classmethod
    def load(cls) -> "Settings":
        cfg_path = PROJECT_ROOT / "config" / "config.yaml"
        data: dict[str, Any] = {}
        if cfg_path.exists():
            with cfg_path.open("r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}

        s = cls()

        # App
        app = data.get("app", {})
        s.app_name = os.getenv("APP_NAME", app.get("name", s.app_name))
        s.app_version = app.get("version", s.app_version)
        s.host = os.getenv("APP_HOST", app.get("host", s.host))
        s.port = int(os.getenv("APP_PORT", app.get("port", s.port)))
        s.debug = str(os.getenv("APP_DEBUG", app.get("debug", s.debug))).lower() == "true"
        s.cors_origins = [o.strip() for o in os.getenv(
            "CORS_ORIGINS", ",".join(app.get("cors_origins", s.cors_origins))
        ).split(",") if o.strip()]

        # Paths
        paths = data.get("paths", {})
        s.models_dir = _resolve(os.getenv("MODELS_DIR", paths.get("models_dir", "models")))
        s.outputs_dir = _resolve(os.getenv("OUTPUTS_DIR", paths.get("outputs_dir", "outputs")))
        s.uploads_dir = _resolve(os.getenv("UPLOADS_DIR", paths.get("uploads_dir", "uploads")))
        s.lora_dir = _resolve(os.getenv("LORA_DIR", paths.get("lora_dir", "models/loras")))
        s.controlnet_dir = _resolve(os.getenv("CONTROLNET_DIR", paths.get("controlnet_dir", "models/controlnet")))
        s.ipadapter_dir = _resolve(os.getenv("IPADAPTER_DIR", paths.get("ipadapter_dir", "models/ipadapter")))
        s.gallery_db = _resolve(os.getenv("GALLERY_DB", paths.get("gallery_db", "outputs/gallery.json")))

        # Engine
        eng = data.get("engine", {})
        s.engine_backend = os.getenv("ENGINE_BACKEND", eng.get("backend", s.engine_backend))
        s.comfyui_url = os.getenv("COMFYUI_URL", eng.get("comfyui_url", s.comfyui_url))
        s.auto1111_url = os.getenv("AUTO1111_URL", eng.get("auto1111_url", s.auto1111_url))
        s.device = os.getenv("DEVICE", eng.get("device", s.device))
        s.use_fp16 = str(os.getenv("USE_FP16", eng.get("use_fp16", s.use_fp16))).lower() == "true"
        s.use_xformers = str(os.getenv("USE_XFORMERS", eng.get("use_xformers", s.use_xformers))).lower() == "true"
        s.enable_attention_slicing = str(os.getenv(
            "ENABLE_ATTENTION_SLICING", eng.get("enable_attention_slicing", s.enable_attention_slicing))).lower() == "true"
        s.enable_model_cpu_offload = str(os.getenv(
            "ENABLE_MODEL_CPU_OFFLOAD", eng.get("enable_model_cpu_offload", s.enable_model_cpu_offload))).lower() == "true"
        s.enable_sequential_cpu_offload = str(os.getenv(
            "ENABLE_SEQUENTIAL_CPU_OFFLOAD", eng.get("enable_sequential_cpu_offload", s.enable_sequential_cpu_offload))).lower() == "true"
        s.max_workers = int(os.getenv("MAX_WORKERS", eng.get("max_workers", s.max_workers)))

        # Model registry
        s.models = [ModelDef(**m) for m in data.get("models", [])]
        s.controlnet = [ControlNetDef(**c) for c in data.get("controlnet", {}).get("preprocessors", [])]
        s.ip_adapter = [PresetDef(**p) for p in data.get("ip_adapter", {}).get("presets", [])]
        s.upscalers = [UpscalerDef(**u) for u in data.get("upscalers", [])]

        s.defaults = data.get("defaults", {})
        s.ui = data.get("ui", {})
        s.system = data.get("system", {})

        s.hf_token = os.getenv("HF_TOKEN", "")
        s.hf_home = _resolve(os.getenv("HF_HOME", "models/hf_cache"))

        s.__post_init__()
        return s


# Singleton
settings = Settings.load()
