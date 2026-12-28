import type { Metadata } from "next";
import { searchIndexingEnabled, siteOrigin } from "@/lib/seo";

import "@/styles/globals.css";
import "@/styles/cms-photo.css";

export const metadata: Metadata = {
  metadataBase: new URL(siteOrigin),
  title: "TORENOVATE | Home Renovation & General Contracting",
  description: "Explore renovation services, real projects and the renovation process at TORENOVATE.",
  robots: { index: searchIndexingEnabled, follow: searchIndexingEnabled },
  verification: process.env.GOOGLE_SITE_VERIFICATION?.trim()
    ? { google: process.env.GOOGLE_SITE_VERIFICATION.trim() }
    : undefined,
  icons: { icon: "/brand/torenovate-favicon.png" },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en-CA">
      <body>{children}</body>
    </html>
  );
}

