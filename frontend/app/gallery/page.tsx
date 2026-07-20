"use client";

import * as React from "react";
import Link from "next/link";
import { Trash2, Download, Info } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from "@/components/ui/dialog";
import { api } from "@/lib/api";
import { downloadDataUri, formatDate } from "@/lib/utils";
import { API_BASE } from "@/lib/api";
import type { GalleryEntry } from "@/types";

export default function GalleryPage() {
  const [entries, setEntries] = React.useState<GalleryEntry[]>([]);
  const [meta, setMeta] = React.useState<GalleryEntry | null>(null);
  const [loading, setLoading] = React.useState(true);

  const load = () => {
    api.get("/api/gallery").then(setEntries).catch(() => {}).finally(() => setLoading(false));
  };
  React.useEffect(load, []);

  const remove = async (id: string) => {
    await fetch(`${API_BASE}/api/gallery/${id}`, { method: "DELETE" }).then(() => load());
  };

  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold">Gallery</h1>
      {loading && <p className="text-muted-foreground">Loading…</p>}
      {!loading && entries.length === 0 && (
        <p className="text-muted-foreground">No generations yet. Go to Generate to create one.</p>
      )}
      <div className="grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-4">
        {entries.map((e) => (
          <Card key={e.id} className="overflow-hidden">
            <img
              src={e.thumb ? `${API_BASE}/${e.thumb.replace(/^outputs\//, "outputs/")}` : `${API_BASE}/${e.image_path.replace(/^outputs\//, "outputs/")}`}
              alt={e.prompt}
              className="aspect-square w-full object-cover"
            />
            <CardContent className="space-y-2 p-3">
              <p className="line-clamp-2 text-xs text-muted-foreground">{e.prompt}</p>
              <div className="flex flex-wrap gap-1">
                <Badge variant="secondary">{e.model_id}</Badge>
                <Badge variant="secondary">{e.seed}</Badge>
              </div>
              <p className="text-[10px] text-muted-foreground">{formatDate(e.created_at)}</p>
              <div className="flex gap-1">
                <Button size="sm" variant="outline" className="flex-1"
                  onClick={() => setMeta(e)}><Info className="h-3 w-3" /></Button>
                <Button size="sm" variant="outline" className="flex-1"
                  onClick={() => downloadDataUri(`${API_BASE}/${e.image_path.replace(/^outputs\//, "outputs/")}`, `${e.id}.png`)}>
                  <Download className="h-3 w-3" />
                </Button>
                <Button size="sm" variant="destructive" className="flex-1" onClick={() => remove(e.id)}>
                  <Trash2 className="h-3 w-3" />
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <Dialog open={!!meta} onOpenChange={(o) => !o && setMeta(null)}>
        <DialogContent>
          <DialogHeader><DialogTitle>Metadata</DialogTitle></DialogHeader>
          {meta && (
            <div className="space-y-2 text-sm">
              <img src={`${API_BASE}/${meta.image_path.replace(/^outputs\//, "outputs/")}`} className="w-full rounded-lg" />
              <DialogDescription>Prompt</DialogDescription>
              <p className="text-xs">{meta.prompt}</p>
              <DialogDescription>Negative</DialogDescription>
              <p className="text-xs">{meta.negative_prompt}</p>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <span>Model: {meta.model_id}</span>
                <span>Seed: {meta.seed}</span>
                <span>Resolution: {meta.width}×{meta.height}</span>
                <span>Date: {formatDate(meta.created_at)}</span>
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>
    </div>
  );
}
