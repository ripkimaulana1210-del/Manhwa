# ManhwaAI API Reference

Base URL: `http://localhost:8000` (configurable). All responses are JSON
unless noted. Realtime progress is delivered over WebSocket.

## Endpoints

### Health
- `GET /` — app info
- `GET /health` — `{"status":"ok"}`

### Generation
- `POST /api/image2image` — body: `GenerationRequest`. Requires `init_image`.
  Returns `{"task_id", "status"}`.
- `POST /api/txt2image` — body: `GenerationRequest` (no `init_image`).
- `GET /api/task/{task_id}` — current status / result.
  ```json
  {
    "id": "...", "type": "image2image", "status": "completed",
    "progress": 1.0, "message": "Done",
    "result": { "images": ["data:image/png;base64,..."], "seed": 123, "elapsed_sec": 4.2 }
  }
  ```

`GenerationRequest` fields:
| field | type | default | notes |
|-------|------|---------|-------|
| prompt | string | — | required |
| negative_prompt | string | "" | |
| model_id | string | flux-dev | see `/api/models` |
| denoise_strength | float | 0.65 | |
| cfg_scale | float | 7.0 | |
| steps | int | 30 | |
| seed | int | -1 | -1 = random |
| width/height | int | 1024 | |
| sampler | string | dpmpp_2m | |
| batch_size | int | 1 | |
| controlnets[] | ControlNetUnit | [] | preprocessor, enabled, weight, image |
| ip_adapters[] | IPAdapterUnit | [] | preset, enabled, weight, image |
| loras[] | LoRAUnit | [] | name, enabled, weight |
| init_image | string | null | base64 data URI or path |
| face_restore | bool | false | |
| character_consistency / style_consistency | bool | false | |

### Models
- `GET /api/models` — list `ModelInfo[]` (id, name, type, repo, capabilities).
- `GET /api/models/active` — current default model.

### ControlNet
- `GET /api/controlnet` — list preprocessors.
- `POST /api/controlnet/preview` — `multipart`: `preprocessor`, `image` →
  returns base64 preview of the conditioning map.

### IP-Adapter
- `GET /api/ip-adapter` — list presets (faceid, faceplus, style).

### LoRA
- `GET /api/lora` — list installed LoRAs + state.
- `POST /api/lora/install` — `multipart` file upload (`.safetensors`).
- `POST /api/lora/set` — `form`: `name`, `enabled`, `weight`.

### Upscale
- `GET /api/upscale/models` — list upscalers.
- `POST /api/upscale` — `multipart`: `upscaler`, `factor`, `image`.

### Inpaint / Outpaint
- `POST /api/inpaint` — `InpaintRequest` (image, mask base64, prompt...).
- `POST /api/outpaint` — `OutpaintRequest` (image, left/right/top/bottom, prompt).

### Gallery
- `GET /api/gallery` — list history entries.
- `DELETE /api/gallery/{id}` — delete entry.

### Settings / System
- `GET /api/settings` — theme, language, engine, GPU/memory flags.
- `GET /api/system/info` — platform, GPU name/memory, torch version.

### WebSocket
- `WS /api/ws/{task_id}` — streams progress events:
  `{"id","type","status","progress","message","error"}`.

## Image format
All generated images are returned as `data:image/png;base64,...` data URIs.
Masks use white = area to modify.
