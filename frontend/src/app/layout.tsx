import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { SystemHeader } from "@/components/layout/system-header";
import { SystemFooter } from "@/components/layout/system-footer";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "AI Tool Radar | System Terminal",
  description: "A solid-terminal aesthetic for AI tools discovery and classification.",
  icons: {
    icon: "/favicon.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        suppressHydrationWarning
        className={`${geistSans.variable} ${geistMono.variable} antialiased min-h-screen bg-background text-foreground flex flex-col font-sans selection:bg-accent selection:text-black tech-grid`}
      >
        <SystemHeader />
        <main className="flex-1 pb-14 pt-2">
          {children}
        </main>
        <SystemFooter />
      </body>
    </html>
  );
}
