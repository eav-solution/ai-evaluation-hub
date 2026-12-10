import type {Metadata} from "next";
import Script from "next/script";
import type {ReactNode} from "react";

import {APPEARANCE_SCRIPT} from "@/lib/appearance";

import "./globals.css";

export const metadata: Metadata = {
  title: "AI Evaluation Hub",
  description: "Evaluate LLM, RAG, and agent quality in one place.",
};

export default function RootLayout({children}: {children: ReactNode}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <Script id="appearance" strategy="beforeInteractive">{APPEARANCE_SCRIPT}</Script>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Instrument+Sans:ital,wght@0,400..700;1,400..700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body>{children}</body>
    </html>
  );
}
