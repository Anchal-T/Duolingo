"use client";

import type { ReactNode } from "react";
import { usePathname } from "next/navigation";

import { BottomNav, SideNav } from "@/components/layout/BottomNav";
import { TopBar } from "@/components/layout/TopBar";
import { ToastProvider } from "@/components/ui/Toast";

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const isLesson = pathname.startsWith("/lesson");

  if (isLesson) {
    return <ToastProvider lesson>{children}</ToastProvider>;
  }

  return (
    <ToastProvider>
      <div className="app-frame">
        <SideNav />
        <div>
          <TopBar />
          <div className="app-content">{children}</div>
        </div>
        <BottomNav />
      </div>
    </ToastProvider>
  );
}
