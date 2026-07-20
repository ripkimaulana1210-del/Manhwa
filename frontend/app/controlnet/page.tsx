"use client";

import * as React from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { UploadDropzone } from "@/components/common/upload-dropzone";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import type { ControlNetInfo } from "@/types";

export default function ControlNetPage() {
  const [list, setList] = React.useState<ControlNetInfo[]>([]);
  const [image, setImage] = React.useState<string | null>(null);
  const [preview, setPreview] = React.useState<{ id: string; uri: string } | null>(null);
  const [busy, setBusy] = React.useState(false);

  React.useEffect(() => {
    api.get("/api/controlnet").then(setList).catch(() => {});
  }, []);

  const runPreview = async (id: string) => {
    if (!image) return;
    setBusy(true);
    try {
      const form = new FormData();
      form.append("preprocessor", id);
      const blob = await (await fetch(image)).blob();
      form.append("image", blob, "img.png");
      const res = await api.postForm("/api/controlnet/preview", form);
      setPreview({ id, uri: res.preview });
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold">ControlNet</h1>
      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader><CardTitle className="text-base">Reference Image</CardTitle></CardHeader>
          <CardContent>
            {image ? (
              <img src={image} alt="ref" className="max-h-72 rounded-lg" />
            ) : (
              <UploadDropzone onImage={setImage} />
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle className="text-base">Preprocessors</CardTitle></CardHeader>
          <CardContent className="grid grid-cols-2 gap-2">
            {list.map((c) => (
              <Button key={c.id} variant="outline" disabled={!image || busy}
                onClick={() => runPreview(c.id)}>
                {c.name}
              </Button>
            ))}
          </CardContent>
        </Card>
      </div>

      {preview && (
        <div className="mt-6">
          <h2 className="mb-2 text-lg font-semibold">Preview — {preview.id}</h2>
          <img src={preview.uri} alt="cond" className="max-h-96 rounded-lg border" />
        </div>
      )}
    </div>
  );
}
