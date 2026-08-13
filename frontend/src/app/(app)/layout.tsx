import { BottomNav } from "@/components/layout/BottomNav";
import { TopBar } from "@/components/layout/TopBar";

export default function AppLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <TopBar />
      <main style={{ paddingBottom: "calc(var(--bottom-nav-height) + var(--space-5))" }}>
        {children}
      </main>
      <BottomNav />
    </>
  );
}
