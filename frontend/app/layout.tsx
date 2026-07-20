import "./globals.css";
import type { Metadata } from "next";
import { ThemeProvider } from "@/components/theme-provider";
import { Navbar } from "@/components/common/navbar";
import { ErrorBoundary } from "@/components/common/error-boundary";

export const metadata: Metadata = {
  title: "ManhwaAI — AI Manhwa/Anime Generator",
  description:
    "Transform your photos into high-quality manhwa & anime illustrations locally.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen antialiased">
        <ThemeProvider>
          <Navbar />
          <main className="container mx-auto px-4 py-6 max-w-7xl">
            <ErrorBoundary>{children}</ErrorBoundary>
          </main>
        </ThemeProvider>
      </body>
    </html>
  );
}
