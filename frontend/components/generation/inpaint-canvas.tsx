"use client";

import * as React from "react";
import { cn } from "@/lib/utils";

interface InpaintCanvasProps {
  image: string;
  mask: string | null;
  onMaskChange: (mask: string) => void;
  brushSize?: number;
  mode?: "brush" | "eraser";
}

/**
 * Canvas-based inpainting tool: draw a mask over the image.
 * White = area to regenerate. Provides brush + eraser.
 *
 * FIXES:
 * - Typo "eraser" -> correct mode check.
 * - useEffect no longer depends on `mask` (which is produced by this same
 *   component), preventing an infinite re-render / removeChild loop.
 * - mask is emitted on pointer-up only, not on every mouse move, so the
 *   parent does not re-render on each paint stroke.
 */
export function InpaintCanvas({
  image,
  mask,
  onMaskChange,
  brushSize = 30,
  mode = "brush",
}: InpaintCanvasProps) {
  const canvasRef = React.useRef<HTMLCanvasElement>(null);
  const maskCanvasRef = React.useRef<HTMLCanvasElement>(null);
  const drawing = React.useRef(false);
  const dirty = React.useRef(false);

  // Draw base image + existing mask once when the source image changes.
  React.useEffect(() => {
    const img = new Image();
    img.onload = () => {
      const c = canvasRef.current;
      const m = maskCanvasRef.current;
      if (!c || !m) return;
      c.width = img.width;
      c.height = img.height;
      c.getContext("2d")!.drawImage(img, 0, 0);
      m.width = img.width;
      m.height = img.height;
      if (mask) {
        const mi = new Image();
        mi.onload = () => m.getContext("2d")!.drawImage(mi, 0, 0);
        mi.src = mask;
      }
    };
    img.src = image;
  }, [image]); // eslint-disable-line react-hooks/exhaustive-deps

  const paint = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!drawing.current) return;
    const m = maskCanvasRef.current;
    if (!m) return;
    const rect = m.getBoundingClientRect();
    const scaleX = m.width / rect.width;
    const scaleY = m.height / rect.height;
    const x = (e.clientX - rect.left) * scaleX;
    const y = (e.clientY - rect.top) * scaleY;
    const ctx = m.getContext("2d")!;
    ctx.globalCompositeOperation = mode === "eraser" ? "destination-out" : "source-over";
    ctx.fillStyle = "white";
    ctx.beginPath();
    ctx.arc(x, y, brushSize * scaleX, 0, Math.PI * 2);
    ctx.fill();
    dirty.current = true;
  };

  const commit = () => {
    const m = maskCanvasRef.current;
    if (m && dirty.current) {
      onMaskChange(m.toDataURL());
      dirty.current = false;
    }
  };

  return (
    <div className="relative inline-block">
      <canvas ref={canvasRef} className="max-w-full rounded-lg" />
      <canvas
        ref={maskCanvasRef}
        className="absolute left-0 top-0 max-w-full cursor-crosshair opacity-50"
        style={{ mixBlendMode: "screen" }}
        onMouseDown={() => (drawing.current = true)}
        onMouseUp={() => {
          drawing.current = false;
          commit();
        }}
        onMouseLeave={() => {
          drawing.current = false;
          commit();
        }}
        onMouseMove={paint}
      />
    </div>
  );
}
