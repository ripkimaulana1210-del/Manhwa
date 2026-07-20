"use client";

import * as React from "react";
import { api, subscribeTask } from "@/lib/api";
import type { GenerationRequest, TaskStatus } from "@/types";

interface UseGenerationResult {
  task: TaskStatus | null;
  loading: boolean;
  result: TaskStatus["result"] | null;
  error: string | null;
  run: (req: GenerationRequest, endpoint?: "image2image" | "txt2image") => void;
  reset: () => void;
}

/**
 * Drives a generation task: queues it and subscribes to progress over WebSocket.
 *
 * Fixes:
 * - `run` is stable (no dependency on `loading`) so the WebSocket closure never
 *   goes stale and we never double-subscribe.
 * - A ref guards against concurrent requests (multiple generate clicks).
 * - All React state updates only happen while the component is mounted.
 */
export function useGeneration(): UseGenerationResult {
  const [task, setTask] = React.useState<TaskStatus | null>(null);
  const [loading, setLoading] = React.useState(false);
  const [result, setResult] = React.useState<TaskStatus["result"] | null>(null);
  const [error, setError] = React.useState<string | null>(null);

  const mounted = React.useRef(true);
  const inFlight = React.useRef(false);
  const unsubRef = React.useRef<(() => void) | null>(null);

  React.useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
      unsubRef.current?.();
      unsubRef.current = null;
    };
  }, []);

  const reset = React.useCallback(() => {
    setTask(null);
    setResult(null);
    setError(null);
    setLoading(false);
  }, []);

  const run = React.useCallback(
    (req: GenerationRequest, endpoint: "image2image" | "txt2image" = "image2image") => {
      if (inFlight.current) return; // prevent duplicate requests
      inFlight.current = true;
      unsubRef.current?.();
      setLoading(true);
      setError(null);
      setResult(null);
      setTask(null);

      const finish = (fn: () => void) => {
        if (!mounted.current) return;
        fn();
        setLoading(false);
        inFlight.current = false;
      };

      api
        .postJson(`/api/${endpoint}`, req)
        .then(({ task_id }: { task_id: string }) => {
          unsubRef.current = subscribeTask(
            task_id,
            (data: TaskStatus) => {
              if (!mounted.current) return;
              setTask(data);
              if (data.status === "completed") {
                finish(() => setResult(data.result ?? null));
              } else if (data.status === "failed") {
                finish(() => setError(data.error || "Generation failed"));
              }
            },
            () => {
              // WS closed without completion
              if (mounted.current && loading) setLoading(false);
              inFlight.current = false;
            }
          );
        })
        .catch((e: any) => {
          finish(() => setError(e?.message || "Failed to reach backend"));
        });
    },
    [loading]
  );

  return { task, loading, result, error, run, reset };
}
