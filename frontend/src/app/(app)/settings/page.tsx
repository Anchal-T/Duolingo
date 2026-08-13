"use client";

import { useRouter } from "next/navigation";

import { logout } from "@/lib/api";
import { Button } from "@/components/ui/Button";

export default function SettingsPage() {
  const router = useRouter();

  const signOut = async () => {
    await logout();
    router.push("/login");
    router.refresh();
  };

  return (
    <div className="page">
      <h1>Settings</h1>
      <ul style={{ listStyle: "none", padding: 0, display: "flex", flexDirection: "column", gap: 12 }}>
        <PlaceholderRow title="Profile" detail="Name, email, and password — coming soon." />
        <PlaceholderRow title="Notifications" detail="Streak reminders — coming soon." />
        <PlaceholderRow title="Pronunciation" detail="Speech recognition exercises — coming soon." />
        <PlaceholderRow title="Dark mode" detail="Coming soon." />
      </ul>
      <div style={{ marginTop: 32 }}>
        <Button type="button" variant="secondary" onClick={() => void signOut()}>
          Log out
        </Button>
      </div>
    </div>
  );
}

function PlaceholderRow({ title, detail }: { title: string; detail: string }) {
  return (
    <li className="card">
      <div style={{ fontWeight: 800 }}>{title}</div>
      <div style={{ color: "var(--duo-text-light)", fontSize: 14 }}>{detail}</div>
    </li>
  );
}
