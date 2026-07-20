"use client";

import * as React from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import { useTheme } from "@/components/theme-provider";
import type { SettingsResponse, SystemInfo } from "@/types";

export default function SettingsPage() {
  const { theme, setTheme } = useTheme();
  const [settings, setSettings] = React.useState<SettingsResponse | null>(null);
  const [sys, setSys] = React.useState<SystemInfo | null>(null);

  React.useEffect(() => {
    api.get("/api/settings").then(setSettings).catch(() => {});
    api.get("/api/system/info").then(setSys).catch(() => {});
  }, []);

  return (
    <div className="max-w-3xl">
      <h1 className="mb-4 text-2xl font-bold">Settings</h1>

      <Card className="mb-4">
        <CardHeader><CardTitle className="text-base">System</CardTitle></CardHeader>
        <CardContent className="space-y-2 text-sm">
          {sys ? (
            <>
              <Row k="Platform" v={sys.platform} />
              <Row k="Python" v={sys.python_version} />
              <Row k="CPU cores" v={String(sys.cpu_count)} />
              <Row k="Torch" v={sys.torch_available} />
              <div className="flex items-center justify-between">
                <span>GPU</span>
                {sys.gpu.available ? (
                  <span className="flex items-center gap-2">
                    <Badge className="bg-primary/15 text-primary">{sys.gpu.name}</Badge>
                    <Badge variant="secondary">{sys.gpu.memory_total_gb} GB</Badge>
                    <Badge variant="secondary">{sys.gpu.device}</Badge>
                  </span>
                ) : (
                  <Badge variant="destructive">CPU only</Badge>
                )}
              </div>
            </>
          ) : (
            <p className="text-muted-foreground">Detecting…</p>
          )}
        </CardContent>
      </Card>

      <Card className="mb-4">
        <CardHeader><CardTitle className="text-base">Appearance</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <Label>Theme</Label>
            <Select value={theme} onValueChange={(v) => setTheme(v as "dark" | "light")}>
              <SelectTrigger className="w-40"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="dark">Dark</SelectItem>
                <SelectItem value="light">Light</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="flex items-center justify-between">
            <Label>Language</Label>
            <Select value={settings?.language || "en"}
              onValueChange={() => {}}>
              <SelectTrigger className="w-40"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="en">English</SelectItem>
                <SelectItem value="ko">Korean</SelectItem>
                <SelectItem value="ja">Japanese</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle className="text-base">Memory & Performance</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          <Row k="Engine" v={settings?.engine_backend || "—"} />
          <Row k="Device" v={settings?.device || "—"} />
          <div className="flex items-center justify-between">
            <Label>FP16 (half precision)</Label>
            <Switch checked={settings?.fp16 ?? false} />
          </div>
          <div className="flex items-center justify-between">
            <Label>xFormers</Label>
            <Switch checked={settings?.xformers ?? false} />
          </div>
          <div className="flex items-center justify-between">
            <Label>Auto-detect GPU</Label>
            <Switch checked={settings?.auto_detect_gpu ?? false} />
          </div>
          <div className="flex items-center justify-between">
            <Label>Low VRAM mode</Label>
            <Switch checked={settings?.low_vram_mode ?? false} />
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function Row({ k, v }: { k: string; v: string }) {
  return (
    <div className="flex items-center justify-between">
      <span>{k}</span>
      <span className="text-muted-foreground">{v}</span>
    </div>
  );
}
