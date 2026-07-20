"use client";

import * as React from "react";
import { cn } from "@/lib/utils";

interface CompareSliderProps {
  before: string;
  after: string;
  className?: string;
}

/**
 * Before/after image comparison slider (bonus feature).
 *
 * FIX: previously read `ref.current.clientWidth` DURING render and wrote it as
 * an inline <img width>. Reading layout during render + a width that changes
 * on every drag desynced the DOM from React's vdom and triggered
 * "removeChild ... is not a child of this node" on re-render.
 *
 * Now the before-image is sized purely with CSS (absolute + inset-0 + w-full)
 * so React owns the DOM entirely and no layout is read in the render path.
 */
export function CompareSlider({ before, after, className }: CompareSliderProps) {
  const [pos, setPos] = React.useState(50);
  const containerRef = React.useRef<HTMLDivElement>(null);
  const dragging = React.useRef(false);

  const updateFromClientX = React.useCallback((clientX: number) => {
    const rect = containerRef.current?.getBoundingClientRect();
    if (!rect || rect.width === 0) return;
    const pct = ((clientX - rect.left) / rect.width) * 100;
    setPos(Math.max(0, Math.min(100, pct)));
  }, []);

  return (
    <div
      ref={containerRef}
      className={cn("relative select-none overflow-hidden rounded-lg", className)}
      onMouseMove={(e) => dragging.current && updateFromClientX(e.clientX)}
      onMouseUp={() => (dragging.current = false)}
      onMouseLeave={() => (dragging.current = false)}
      onTouchMove={(e) => updateFromClientX(e.touches[0].clientX)}
    >
      <img src={after} alt="after" className="block w-full" draggable={false} />

      <div className="absolute inset-0 overflow-hidden" style={{ width: `${pos}%` }}>
        <img
          src={before}
          alt="before"
          className="absolute inset-0 h-full w-full object-cover"
          draggable={false}
        />
      </div>

      <div
        className="absolute inset-y-0 z-10 w-1 cursor-ew-resize bg-primary"
        style={{ left: `${pos}%` }}
        onMouseDown={() => (dragging.current = true)}
        onTouchStart={(e) => {
          dragging.current = true;
          updateFromClientX(e.touches[0].clientX);
        }}
      >
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 rounded-full bg-primary px-1 text-[10px] text-primary-foreground">
          ⇆
        </div>
      </div>
    </div>
  );
}
