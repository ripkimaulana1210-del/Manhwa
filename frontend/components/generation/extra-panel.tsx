"use client";

import * as React from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Switch } from "@/components/ui/switch";
import { Slider } from "@/components/ui/slider";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { UploadDropzone } from "@/components/common/upload-dropzone";
import type { ControlNetInfo, IPAdapterInfo, LoRAInfo } from "@/types";

export interface ExtraState {
  controlnets: { id: string; enabled: boolean; weight: number; image: string | null }[];
  ipAdapters: { id: string; enabled: boolean; weight: number; image: string | null }[];
  loras: { name: string; enabled: boolean; weight: number }[];
}

export function ExtraPanel({
  extra,
  setExtra,
  controlnets,
  ipAdapters,
  loras,
}: {
  extra: ExtraState;
  setExtra: React.Dispatch<React.SetStateAction<ExtraState>>;
  controlnets: ControlNetInfo[];
  ipAdapters: IPAdapterInfo[];
  loras: LoRAInfo[];
}) {
  return (
    <div className="space-y-4">
      <Card>
        <CardHeader><CardTitle className="text-base">ControlNet</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          {controlnets.map((c) => {
            const unit = extra.controlnets.find((u) => u.id === c.id) || {
              id: c.id, enabled: false, weight: 1, image: null,
            };
            const update = (patch: Partial<typeof unit>) =>
              setExtra((s) => ({
                ...s,
                controlnets: [
                  ...s.controlnets.filter((u) => u.id !== c.id),
                  { ...unit, ...patch },
                ],
              }));
            return (
              <div key={c.id} className="rounded-lg border p-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium">{c.name}</span>
                  <Switch checked={unit.enabled} onCheckedChange={(v) => update({ enabled: v })} />
                </div>
                {unit.enabled && (
                  <div className="mt-2 space-y-2">
                    <Slider value={[unit.weight]} min={0} max={2} step={0.05}
                      onValueChange={(v) => update({ weight: v[0] })} />
                    {!unit.image && (
                      <UploadDropzone
                        label={`Upload ${c.name} reference (optional)`}
                        onImage={(uri) => update({ image: uri })}
                        className="p-3 text-xs"
                      />
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle className="text-base">IP-Adapter</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          {ipAdapters.map((p) => {
            const unit = extra.ipAdapters.find((u) => u.id === p.id) || {
              id: p.id, enabled: false, weight: 0.8, image: null,
            };
            const update = (patch: Partial<typeof unit>) =>
              setExtra((s) => ({
                ...s,
                ipAdapters: [
                  ...s.ipAdapters.filter((u) => u.id !== p.id),
                  { ...unit, ...patch },
                ],
              }));
            return (
              <div key={p.id} className="rounded-lg border p-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium">{p.name}</span>
                  <Switch checked={unit.enabled} onCheckedChange={(v) => update({ enabled: v })} />
                </div>
                {unit.enabled && (
                  <div className="mt-2 space-y-2">
                    <Slider value={[unit.weight]} min={0} max={1} step={0.05}
                      onValueChange={(v) => update({ weight: v[0] })} />
                    {!unit.image && (
                      <UploadDropzone
                        label="Upload reference image"
                        onImage={(uri) => update({ image: uri })}
                        className="p-3 text-xs"
                      />
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle className="text-base">LoRA</CardTitle></CardHeader>
        <CardContent className="space-y-2">
          {loras.length === 0 && (
            <p className="text-xs text-muted-foreground">No LoRAs installed. Add them on the LoRA page.</p>
          )}
          {loras.map((l) => {
            const unit = extra.loras.find((u) => u.name === l.name) || {
              name: l.name, enabled: l.enabled, weight: l.weight,
            };
            const update = (patch: Partial<typeof unit>) =>
              setExtra((s) => ({
                ...s,
                loras: [...s.loras.filter((u) => u.name !== l.name), { ...unit, ...patch }],
              }));
            return (
              <div key={l.name} className="flex items-center justify-between gap-2 rounded-lg border p-2">
                <span className="text-sm">{l.name}</span>
                <div className="flex items-center gap-2">
                  <span className="w-16">
                    <Slider value={[unit.weight]} min={0} max={1.5} step={0.05}
                      onValueChange={(v) => update({ weight: v[0] })} />
                  </span>
                  <Switch checked={unit.enabled} onCheckedChange={(v) => update({ enabled: v })} />
                </div>
              </div>
            );
          })}
        </CardContent>
      </Card>
    </div>
  );
}
