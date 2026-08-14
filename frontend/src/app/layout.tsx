import type { Metadata } from "next";
import { Nunito } from "next/font/google";

import { Providers } from "@/components/layout/Providers";
import { THEME_BOOTSTRAP } from "@/lib/theme-bootstrap";

import "./globals.css";

const nunito = Nunito({
  subsets: ["latin"],
  variable: "--font-nunito",
  weight: ["400", "600", "700", "800", "900"],
  display: "swap",
  preload: false,
});

export const metadata: Metadata = {
  title: "Duolingo Clone",
  description: "A Duolingo-style language learning app",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${nunito.variable} ${nunito.className}`}>
        <script dangerouslySetInnerHTML={{ __html: THEME_BOOTSTRAP }} />
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
