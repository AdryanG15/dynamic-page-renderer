import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "Dynamic Page Renderer",
  description: "A tiny CMS-driven page builder built with Next.js.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
