"use client";

import * as React from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import { Switch } from "@/components/ui/switch";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { UploadDropzone } from "@/components/common/upload-dropzone";
import { Badge } from "@/components/ui/badge";
import type { ControlNetInfo, IPAdapterInfo, LoRAInfo, ModelInfo } from "@/types";

export interface GenerateState {
  initImage: string | null;
  prompt: string;
  negativePrompt: string;
  modelId: string;
  denoise: number;
  cfg: number;
  steps: number;
  seed: number;
  width: number;
  height: number;
  batchSize: number;
  faceRestore: boolean;
  charConsistency: boolean;
  styleConsistency: boolean;
}

export const defaultState: GenerateState = {
  initImage: null,
  prompt: "",
  negativePrompt: "",
  modelId: "flux-dev",
  denoise: 0.65,
  cfg: 7,
  steps: 30,
  seed: -1,
  width: 1024,
  height: 1024,
  batchSize: 1,
  faceRestore: false,
  charConsistency: false,
  styleConsistency: false,
};

interface Props {
  state: GenerateState;
  setState: React.Dispatch<React.SetStateAction<GenerateState>>;
  models: ModelInfo[];
  controlnets: ControlNetInfo[];
  ipAdapters: IPAdapterInfo[];
  loras: LoRAInfo[];
}

export function GeneratePanel({ state, setState, models, controlnets, ipAdapters, loras }: Props) {
  const set = <K extends keyof GenerateState>(k: K, v: GenerateState[K]) =>
    setState((s) => ({ ...s, [k]: v }));

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Source Image</CardTitle>
        </CardHeader>
        <CardContent>
          {state.initImage ? (
            <div className="space-y-2">
              <img src={state.initImage} alt="source" className="max-h-64 rounded-lg" />
              <Button variant="outline" size="sm" onClick={() => set("initImage", null)}>
                Remove
              </Button>
            </div>
          ) : (
            <UploadDropzone onImage={(uri) => set("initImage", uri)} />
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Prompt</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <textarea
            value={state.prompt}
            onChange={(e) => set("prompt", e.target.value)}
            placeholder="Describe the manhwa/anime style you want…"
            className="min-h-[80px] w-full rounded-md border bg-background p-3 text-sm"
          />
          <textarea
            value={state.negativePrompt}
            onChange={(e) => set("negativePrompt", e.target.value)}
            placeholder="Negative prompt (what to avoid)"
            className="min-h-[60px] w-full rounded-md border bg-background p-3 text-sm"
          />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Parameters</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-1">
            <Label>Model</Label>
            <Select value={state.modelId} onValueChange={(v) => set("modelId", v)}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                {models.map((m) => (
                  <SelectItem key={m.id} value={m.id}>{m.name}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <ParamSlider label="Denoise Strength" value={state.denoise} min={0} max={1} step={0.01}
            onChange={(v) => set("denoise", v)} />
          <ParamSlider label="CFG Scale" value={state.cfg} min={1} max={20} step={0.5}
            onChange={(v) => set("cfg", v)} />
          <ParamSlider label="Steps" value={state.steps} min={10} max={80} step={1}
            onChange={(v) => set("steps", v)} />
          <ParamSlider label="Batch Size" value={state.batchSize} min={1} max={8} step={1}
            onChange={(v) => set("batchSize", v)} />

          <div className="grid grid-cols-3 gap-2">
            <div className="space-y-1">
              <Label>Seed</Label>
              <Input type="number" value={state.seed}
                onChange={(e) => set("seed", parseInt(e.target.value || "-1"))} />
            </div>
            <div className="space-y-1">
              <Label>Width</Label>
              <Input type="number" value={state.width}
                onChange={(e) => set("width", parseInt(e.target.value || "1024"))} />
            </div>
            <div className="space-y-1">
              <Label>Height</Label>
              <Input type="number" value={state.height}
                onChange={(e) => set("height", parseInt(e.target.value || "1024"))} />
            </div>
          </div>

          <ToggleRow label="Auto Face Restore" checked={state.faceRestore}
            onChange={(v) => set("faceRestore", v)} />
          <ToggleRow label="Character Consistency" checked={state.charConsistency}
            onChange={(v) => set("charConsistency", v)} />
          <ToggleRow label="Style Consistency" checked={state.styleConsistency}
            onChange={(v) => set("styleConsistency", v)} />
        </CardContent>
      </Card>
    </div>
  );
}

function ParamSlider({ label, value, min, max, step, onChange }: {
  label: string; value: number; min: number; max: number; step: number;
  onChange: (v: number) => void;
}) {
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-sm">
        <Label>{label}</Label>
        <span className="text-muted-foreground">{value}</span>
      </div>
      <Slider value={[value]} min={min} max={max} step={step}
        onValueChange={(v) => onChange(v[0])} />
    </div>
  );
}

function ToggleRow({ label, checked, onChange }: {
  label: string; checked: boolean; onChange: (v: boolean) => void;
}) {
  return (
    <div className="flex items-center justify-between">
      <Label>{label}</Label>
      <Switch checked={checked} onCheckedChange={onChange} />
    </div>
  );
}
