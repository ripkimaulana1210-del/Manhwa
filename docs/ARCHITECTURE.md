# ManhwaAI Architecture

## Overview

ManhwaAI is a full-stack, fully-local AI image-to-image application. The
backend is a **FastAPI** service that orchestrates diffusion pipelines and
optionally delegates to **ComfyUI** / **Automatic1111** servers. The frontend
is a **Next.js (App Router) + TailwindCSS + Shadcn UI + Framer Motion** SPA.

```
Browser (Next.js)  <--REST + WebSocket-->  FastAPI (backend)
                                              |
                  +---------------------------+----------------------------+
                  |                           |                            |
            Diffusers engine          ComfyUI (HTTP)              Auto1111 (HTTP)
            (in-process, local)       (local server)             (local server)
```

## Layers

### `core/`
- `config.py` — loads `config/config.yaml` + `.env`, exposes a `settings`
  singleton with resolved absolute paths.
- `device.py` — detects CUDA / MPS / CPU and reports GPU info.
- `queue.py` — async in-memory `TaskQueue` with progress callbacks and
  WebSocket fan-out for realtime progress.
- `logging.py` — structured stdout logging.

### `services/`
- `model_manager.py` — lazy-loads and caches diffusion pipelines per model id.
- `generation_service.py` — the heart of i2i / t2i: assembles ControlNet,
  IP-Adapter, LoRA, face restore, seed + batch, and drives progress.
- `controlnet_service.py` — `controlnet-aux` preprocessors (OpenPose, Canny,
  Depth, Lineart, SoftEdge, Scribble, NormalMap).
- `ip_adapter_service.py` — Face ID / Face Plus / Style reference encoding.
- `lora_service.py` — install / enable / disable / weight LoRAs.
- `upscale_service.py` — ESRGAN / UltraSharp / AnimeSharp (RealESRGAN).
- `inpaint_service.py` — masked region regeneration.
- `outpaint_service.py` — canvas expansion + inpainting.
- `gallery_service.py` — persists + lists history entries.
- `external_engine.py` — delegates to ComfyUI / Auto1111.

### `api/routers/`
Thin HTTP/WebSocket layer mapping requests to services.

## Generation flow (diffusers)

1. Client POSTs `/api/image2image` → a `Task` is queued (`core/queue.py`).
2. `generation_service.generate` runs:
   - `model_manager.load_pipeline(model_id)`
   - LoRA adapters applied via `lora_service.apply_loras`
   - ControlNet units preprocessed → conditioning images
   - IP-Adapter reference encoded → prompt embeds
   - pipeline call with step callback emitting progress (0→1)
   - optional GFPGAN face restore
3. First result image persisted to gallery.
4. WebSocket `/api/ws/{task_id}` streams progress; `/api/task/{id}` returns
   the final result on completion.

## Engine switching

Set `ENGINE_BACKEND` to `diffusers` | `comfyui` | `auto1111`. The routers call
`services.external_engine` instead of `generation_service` for the latter two,
keeping the API identical.

## Extending

- **Add a model:** append to `config/config.yaml` `models:`.
- **Add a ControlNet preprocessor:** add to `controlnet.preprocessors` and map
  in `controlnet_service._get_preprocessor`.
- **Add an upscaler:** add to `upscalers:` and the `_MODELS` dict in
  `upscale_service.py`.
