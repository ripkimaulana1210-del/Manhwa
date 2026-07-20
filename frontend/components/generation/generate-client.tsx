"use client";

import * as React from "react";
import { motion } from "framer-motion";
import { Wand2, Download, Eye, AlertTriangle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { ProgressOverlay } from "@/components/common/progress-overlay";
import { CompareSlider } from "@/components/common/compare-slider";
import { useGeneration } from "@/hooks/use-generation";
import { api } from "@/lib/api";
import { downloadDataUri } from "@/lib/utils";
import { PROMPT_PRESETS } from "@/types";
import {
  defaultState,
  GeneratePanel,
  GenerateState,
} from "@/components/generation/generate-panel";
import { ExtraPanel, ExtraState } from "@/components/generation/extra-panel";
import type {
  ControlNetInfo,
  IPAdapterInfo,
  LoRAInfo,
  ModelInfo,
} from "@/types";

const MAX_IMAGE_BYTES = 12 * 1024 * 1024; // 12 MB

function dataUriSize(dataUri: string): number {
  const comma = dataUri.indexOf(",");
  if (comma === -1) return 0;
  const b64 = dataUri.slice(comma + 1);
  return Math.floor((b64.length * 3) / 4);
}

export default function GenerateClient() {
  const [state, setState] = React.useState<GenerateState>(defaultState);
  const [extra, setExtra] = React.useState<ExtraState>({ controlnets: [], ipAdapters: [], loras: [] });
  const [models, setModels] = React.useState<ModelInfo[]>([]);
  const [controlnets, setControlnets] = React.useState<ControlNetInfo[]>([]);
  const [ipAdapters, setIpAdapters] = React.useState<IPAdapterInfo[]>([]);
  const [loras, setLoras] = React.useState<LoRAInfo[]>([]);
  const [preview, setPreview] = React.useState<string | null>(null);
  const [formError, setFormError] = React.useState<string | null>(null);

  const { task, loading, result, error, run, reset } = useGeneration();

  // Load registry data once; never crash the page if the backend is offline.
  React.useEffect(() => {
    let active = true;
    Promise.all([
      api.get("/api/models").catch(() => []),
      api.get("/api/controlnet").catch(() => []),
      api.get("/api/ip-adapter").catch(() => []),
      api.get("/api/lora").catch(() => []),
    ]).then(([m, c, ip, l]) => {
      if (!active) return;
      const modelList = (m as ModelInfo[]) || [];
      setModels(modelList);
      setControlnets(c as ControlNetInfo[]);
      setIpAdapters(ip as IPAdapterInfo[]);
      setLoras(l as LoRAInfo[]);
      if (modelList[0]) {
        setState((s) => ({ ...s, modelId: modelList[0].id }));
      }
    });
    return () => {
      active = false;
    };
  }, []);

  // Validate everything before sending the request.
  const validate = (): string | null => {
    if (!state.prompt.trim()) return "Please enter a prompt.";
    if (state.initImage) {
      const size = dataUriSize(state.initImage);
      if (size > MAX_IMAGE_BYTES) return "Image is too large (max 12 MB).";
    }
    if (state.width < 64 || state.height < 64) return "Resolution must be at least 64px.";
    if (state.steps < 1) return "Steps must be at least 1.";
    return null;
  };

  const onGenerate = React.useCallback(() => {
    const v = validate();
    if (v) {
      setFormError(v);
      return;
    }
    setFormError(null);

    const req: Record<string, unknown> = {
      prompt: state.prompt,
      negative_prompt: state.negativePrompt,
      model_id: state.modelId,
      denoise_strength: state.denoise,
      cfg_scale: state.cfg,
      steps: state.steps,
      seed: state.seed,
      width: state.width,
      height: state.height,
      batch_size: state.batchSize,
      face_restore: state.faceRestore,
      character_consistency: state.charConsistency,
      style_consistency: state.styleConsistency,
      controlnets: extra.controlnets
        .filter((u) => u.enabled)
        .map((u) => ({ preprocessor: u.id, enabled: true, weight: u.weight, image: u.image })),
      ip_adapters: extra.ipAdapters
        .filter((u) => u.enabled)
        .map((u) => ({ preset: u.id, enabled: true, weight: u.weight, image: u.image })),
      loras: extra.loras
        .filter((u) => u.enabled)
        .map((u) => ({ name: u.name, enabled: true, weight: u.weight })),
    };
    if (state.initImage) req.init_image = state.initImage;

    const endpoint = state.initImage ? "image2image" : "txt2image";
    run(req as any, endpoint);
  }, [state, extra, run]);

  const shownError = formError || error;

  return (
    <div className="grid gap-6 lg:grid-cols-[1fr_1.1fr]">
      {/* Left: controls */}
      <div>
        <div className="mb-3 flex flex-wrap gap-2">
          {PROMPT_PRESETS.map((p) => (
            <button
              key={p.label}
              type="button"
              onClick={() => setState((s) => ({ ...s, prompt: p.prompt, negativePrompt: p.negative }))}
              className="rounded-full border px-3 py-1 text-xs hover:bg-accent"
            >
              {p.label}
            </button>
          ))}
        </div>

        <Tabs defaultValue="main">
          <TabsList className="mb-3">
            <TabsTrigger value="main">Main</TabsTrigger>
            <TabsTrigger value="advanced">ControlNet / IP / LoRA</TabsTrigger>
          </TabsList>
          <TabsContent value="main">
            <GeneratePanel state={state} setState={setState} models={models}
              controlnets={controlnets} ipAdapters={ipAdapters} loras={loras} />
          </TabsContent>
          <TabsContent value="advanced">
            <ExtraPanel extra={extra} setExtra={setExtra} controlnets={controlnets}
              ipAdapters={ipAdapters} loras={loras} />
          </TabsContent>
        </Tabs>
      </div>

      {/* Right: results */}
      <div>
        <div className="sticky top-24">
          {shownError && (
            <div className="mb-4 flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive">
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{shownError}</span>
            </div>
          )}

          <Button
            className="mb-4 w-full"
            size="lg"
            onClick={onGenerate}
            disabled={loading || !state.prompt.trim()}
          >
            <Wand2 className="mr-2 h-4 w-4" />
            {loading ? "Generating…" : state.initImage ? "Image to Image" : "Text to Image"}
          </Button>

          <div className="grid grid-cols-2 gap-3">
            {result?.images.map((img, i) => (
              <motion.div
                key={`result-${i}`}
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="group relative overflow-hidden rounded-lg border"
              >
                <img src={img} alt={`result ${i}`} className="w-full" />
                <div className="absolute right-2 top-2 flex gap-1 opacity-0 transition-opacity group-hover:opacity-100">
                  <Button size="icon" variant="secondary" className="h-8 w-8"
                    onClick={() => setPreview(img)}><Eye className="h-4 w-4" /></Button>
                  <Button size="icon" variant="secondary" className="h-8 w-8"
                    onClick={() => downloadDataUri(img, `manhwai_${i}.png`)}>
                    <Download className="h-4 w-4" />
                  </Button>
                </div>
              </motion.div>
            ))}

            {!result && !loading && (
              <div className="col-span-2 flex h-64 items-center justify-center rounded-lg border border-dashed text-muted-foreground">
                Your generation will appear here
              </div>
            )}

            {loading && !result && (
              <div className="col-span-2 flex h-64 items-center justify-center rounded-lg border border-dashed">
                <div className="shimmer h-full w-full rounded-lg" />
              </div>
            )}
          </div>

          {state.initImage && result?.images[0] && (
            <div className="mt-4">
              <p className="mb-1 text-xs text-muted-foreground">Before / After</p>
              <CompareSlider before={state.initImage} after={result.images[0]} className="w-full" />
            </div>
          )}

          {result && (
            <div className="mt-3 flex items-center justify-between text-xs text-muted-foreground">
              <span>Seed: {result.seed}</span>
              <span>{result.elapsed_sec.toFixed(1)}s</span>
            </div>
          )}
        </div>
      </div>

      <ProgressOverlay open={loading} progress={task?.progress ?? 0} message={task?.message ?? "Starting…"} />

      <Dialog open={!!preview} onOpenChange={(o) => !o && setPreview(null)}>
        <DialogContent className="max-w-3xl">
          <DialogHeader><DialogTitle>Preview</DialogTitle></DialogHeader>
          {preview && <img src={preview} alt="preview" className="w-full rounded-lg" />}
        </DialogContent>
      </Dialog>
    </div>
  );
}
