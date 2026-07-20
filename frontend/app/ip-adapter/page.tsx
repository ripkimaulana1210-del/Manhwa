"use client";

import * as React from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { UploadDropzone } from "@/components/common/upload-dropzone";
import { api } from "@/lib/api";
import type { IPAdapterInfo } from "@/types";

export default function IPAdapterPage() {
  const [list, setList] = React.useState<IPAdapterInfo[]>([]);
  const [refs, setRefs] = React.useState<Record<string, string>>({});

  React.useEffect(() => {
    api.get("/api/ip-adapter").then(setList).catch(() => {});
  }, []);

  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold">IP-Adapter</h1>
      <p className="mb-4 text-sm text-muted-foreground">
        Reference images drive Face ID, Face Plus, or Style adaptation. Used during
        generation on the Generate page (IP-Adapter tab).
      </p>
      <div className="grid gap-4 md:grid-cols-3">
        {list.map((p) => (
          <Card key={p.id}>
            <CardHeader><CardTitle className="text-base">{p.name}</CardTitle></CardHeader>
            <CardContent className="space-y-2">
              <Badge variant="secondary">{p.type}</Badge>
              {refs[p.id] ? (
                <img src={refs[p.id]} alt={p.id} className="rounded-lg" />
              ) : (
                <UploadDropzone onImage={(uri) => setRefs((r) => ({ ...r, [p.id]: uri }))}
                  label={`Upload ${p.name} reference`} />
              )}
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
