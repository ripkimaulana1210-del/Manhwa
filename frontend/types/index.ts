// Shared TypeScript types mirroring the backend schemas.

export interface ControlNetUnit {
  preprocessor: string;
  enabled: boolean;
  weight: number;
  image?: string | null;
}

export interface IPAdapterUnit {
  preset: string;
  enabled: boolean;
  weight: number;
  image?: string | null;
}

export interface LoRAUnit {
  name: string;
  enabled: boolean;
  weight: number;
}

export interface GenerationRequest {
  prompt: string;
  negative_prompt?: string;
  model_id?: string;
  denoise_strength?: number;
  cfg_scale?: number;
  steps?: number;
  seed?: number;
  width?: number;
  height?: number;
  sampler?: string;
  batch_size?: number;
  controlnets?: ControlNetUnit[];
  ip_adapters?: IPAdapterUnit[];
  loras?: LoRAUnit[];
  init_image?: string | null;
  face_restore?: boolean;
  character_consistency?: boolean;
  style_consistency?: boolean;
}

export interface ModelInfo {
  id: string;
  name: string;
  type: string;
  repo: string;
  default: boolean;
  supports_controlnet: boolean;
  supports_ipadapter: boolean;
}

export interface ControlNetInfo {
  id: string;
  name: string;
  type: string;
}

export interface IPAdapterInfo {
  id: string;
  name: string;
  type: string;
}

export interface LoRAInfo {
  name: string;
  size_mb: number;
  enabled: boolean;
  weight: number;
}

export interface UpscalerInfo {
  id: string;
  name: string;
  scale: number;
}

export interface GalleryEntry {
  id: string;
  prompt: string;
  negative_prompt: string;
  model_id: string;
  seed: number;
  width: number;
  height: number;
  created_at: string;
  image_path: string;
  thumb?: string | null;
}

export interface TaskStatus {
  id: string;
  type: string;
  status: string;
  progress: number;
  message: string;
  error?: string | null;
  result?: {
    images: string[];
    seed: number;
    elapsed_sec: number;
  };
}

export interface SettingsResponse {
  theme: string;
  language: string;
  engine_backend: string;
  device: string;
  low_vram_mode: boolean;
  auto_detect_gpu: boolean;
  fp16: boolean;
  xformers: boolean;
}

export interface SystemInfo {
  platform: string;
  python_version: string;
  cpu_count: number;
  gpu: {
    available: boolean;
    device: string;
    name: string;
    memory_total_gb: number;
    memory_free_gb: number;
    cuda_version: string;
  };
  torch_available: string;
}

export const PROMPT_PRESETS: { label: string; prompt: string; negative: string }[] = [
  {
    label: "Manhwa Ink",
    prompt: "manhwa style, clean lineart, cel shading, expressive eyes, soft pastel colors",
    negative: "photo, realistic, 3d, blurry, lowres",
  },
  {
    label: "Anime Pastel",
    prompt: "anime style, pastel tones, soft lighting, detailed hair, sparkle eyes",
    negative: "photorealistic, dark, noisy",
  },
  {
    label: "Webtoon Clean",
    prompt: "korean webtoon, flat color, crisp lines, vibrant, character focus",
    negative: "messy, sketch, oversaturated",
  },
  {
    label: "Cinematic",
    prompt: "cinematic anime, dramatic lighting, detailed background, film grain",
    negative: "flat, dull, deformed",
  },
];
