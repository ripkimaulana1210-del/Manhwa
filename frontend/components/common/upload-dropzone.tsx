"use client";

import * as React from "react";
import { UploadCloud, Camera, Image as ImageIcon } from "lucide-react";
import { cn } from "@/lib/utils";

interface UploadDropzoneProps {
  onImage: (dataUri: string, file: File) => void;
  className?: string;
  label?: string;
  maxBytes?: number;
}

/**
 * Upload / drag&drop / camera capture. Converts to base64 data URI.
 *
 * FIXES:
 * - Validates that the picked file is actually an image and within `maxBytes`
 *   BEFORE invoking onImage (prevents sending huge/invalid files to the backend).
 * - Clicking the "Camera" button no longer also opens the file browser:
 *   the button stops propagation and opens only the camera input.
 * - Local error state so invalid input is reported inline instead of crashing.
 */
export function UploadDropzone({
  onImage,
  className,
  label = "Drop image or click",
  maxBytes = 12 * 1024 * 1024,
}: UploadDropzoneProps) {
  const [drag, setDrag] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);
  const inputRef = React.useRef<HTMLInputElement>(null);
  const cameraRef = React.useRef<HTMLInputElement>(null);

  const handleFile = (file?: File | null) => {
    setError(null);
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      setError("Please choose an image file.");
      return;
    }
    if (file.size > maxBytes) {
      setError(`Image is too large (max ${Math.round(maxBytes / 1024 / 1024)} MB).`);
      return;
    }
    const reader = new FileReader();
    reader.onerror = () => setError("Could not read the file.");
    reader.onload = () => onImage(reader.result as string, file);
    reader.readAsDataURL(file);
  };

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDrag(true);
      }}
      onDragLeave={() => setDrag(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDrag(false);
        handleFile(e.dataTransfer.files?.[0]);
      }}
      onClick={() => inputRef.current?.click()}
      className={cn(
        "flex cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed p-6 text-center transition-colors",
        drag ? "border-primary bg-primary/5" : "border-border hover:border-primary/50",
        className
      )}
    >
      <UploadCloud className="h-8 w-8 text-muted-foreground" />
      <p className="text-sm font-medium">{label}</p>
      <div className="flex gap-3 text-xs text-muted-foreground">
        <span className="flex items-center gap-1"><ImageIcon className="h-3 w-3" /> Browse</span>
        <button
          type="button"
          className="flex items-center gap-1"
          onClick={(e) => {
            e.stopPropagation();
            cameraRef.current?.click();
          }}
        >
          <Camera className="h-3 w-3" /> Camera
        </button>
      </div>
      {error && <p className="text-xs text-destructive">{error}</p>}
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        className="hidden"
        onChange={(e) => {
          handleFile(e.target.files?.[0]);
          e.target.value = "";
        }}
      />
      <input
        ref={cameraRef}
        type="file"
        accept="image/*"
        capture="environment"
        className="hidden"
        onChange={(e) => {
          handleFile(e.target.files?.[0]);
          e.target.value = "";
        }}
      />
    </div>
  );
}
