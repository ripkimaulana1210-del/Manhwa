"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Image, History, Settings, Cpu, Layers, Sparkles, Sun, Moon } from "lucide-react";
import { useTheme } from "@/components/theme-provider";
import { cn } from "@/lib/utils";

const links = [
  { href: "/generate", label: "Generate", icon: Image },
  { href: "/gallery", label: "Gallery", icon: History },
  { href: "/models", label: "Models", icon: Cpu },
  { href: "/controlnet", label: "ControlNet", icon: Layers },
  { href: "/ip-adapter", label: "IP-Adapter", icon: Sparkles },
  { href: "/lora", label: "LoRA", icon: Layers },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function Navbar() {
  const pathname = usePathname();
  const { theme, toggle } = useTheme();

  return (
    <header className="sticky top-0 z-40 w-full border-b bg-background/80 backdrop-blur">
      <div className="container mx-auto flex h-16 max-w-7xl items-center gap-4 px-4">
        <Link href="/generate" className="flex items-center gap-2 font-bold">
          <span className="text-primary text-xl">◆</span>
          <span>ManhwaAI</span>
        </Link>
        <nav className="ml-4 hidden items-center gap-1 md:flex overflow-x-auto">
          {links.map((l) => {
            const active = pathname === l.href;
            const Icon = l.icon;
            return (
              <Link
                key={l.href}
                href={l.href}
                className={cn(
                  "relative flex items-center gap-1.5 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                  active ? "text-primary" : "text-muted-foreground hover:text-foreground"
                )}
              >
                <Icon className="h-4 w-4" />
                {l.label}
                {active && (
                  <span
                    className="absolute inset-x-1 -bottom-px h-0.5 rounded bg-primary"
                  />
                )}
              </Link>
            );
          })}
        </nav>
        <button
          onClick={toggle}
          className="ml-auto flex h-9 w-9 items-center justify-center rounded-md border hover:bg-accent"
          aria-label="Toggle theme"
        >
          {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
        </button>
      </div>
      <nav className="flex items-center gap-1 overflow-x-auto px-4 pb-2 md:hidden">
        {links.map((l) => {
          const active = pathname === l.href;
          const Icon = l.icon;
          return (
            <Link
              key={l.href}
              href={l.href}
              className={cn(
                "flex items-center gap-1 rounded-md px-3 py-1.5 text-xs font-medium",
                active ? "bg-primary/10 text-primary" : "text-muted-foreground"
              )}
            >
              <Icon className="h-3.5 w-3.5" />
              {l.label}
            </Link>
          );
        })}
      </nav>
    </header>
  );
}
