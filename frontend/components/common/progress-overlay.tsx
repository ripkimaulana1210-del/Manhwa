"use client";

import { motion, AnimatePresence } from "framer-motion";
import { Loader2 } from "lucide-react";
import { Progress } from "@/components/ui/progress";

interface ProgressOverlayProps {
  open: boolean;
  progress: number;
  message: string;
}

export function ProgressOverlay({ open, progress, message }: ProgressOverlayProps) {
  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm"
        >
          <div className="w-[320px] rounded-xl border bg-card p-6 shadow-xl">
            <div className="mb-4 flex items-center gap-2 font-semibold">
              <Loader2 className="h-5 w-5 animate-spin text-primary" />
              Generating…
            </div>
            <Progress value={progress} className="mb-2" />
            <p className="text-xs text-muted-foreground">{message}</p>
            <p className="mt-1 text-right text-xs text-muted-foreground">
              {Math.round(progress * 100)}%
            </p>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
