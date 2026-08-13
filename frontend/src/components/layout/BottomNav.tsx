"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { FlameIcon, GemIcon, StarIcon, XpIcon } from "@/components/ui/icons";

const ITEMS = [
  { href: "/learn", label: "Learn", Icon: FlameIcon },
  { href: "/leaderboard", label: "Leaderboard", Icon: XpIcon },
  { href: "/profile", label: "Profile", Icon: StarIcon },
  { href: "/shop", label: "Shop", Icon: GemIcon },
];

export function BottomNav() {
  const pathname = usePathname();

  return (
    <nav
      aria-label="Primary"
      style={{
        position: "fixed",
        bottom: 0,
        left: 0,
        right: 0,
        height: "var(--bottom-nav-height)",
        background: "var(--duo-bg)",
        borderTop: "2px solid var(--duo-border)",
        display: "flex",
        justifyContent: "space-around",
        alignItems: "center",
        zIndex: 20,
      }}
    >
      {ITEMS.map(({ href, label, Icon }) => {
        const active = pathname === href || pathname.startsWith(`${href}/`);
        return (
          <Link
            key={href}
            href={href}
            aria-current={active ? "page" : undefined}
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 2,
              fontSize: 11,
              fontWeight: active ? 900 : 600,
              color: active ? "var(--duo-blue)" : "var(--duo-text-light)",
            }}
          >
            <Icon color={active ? "var(--duo-blue)" : "var(--duo-text-light)"} />
            {label}
          </Link>
        );
      })}
    </nav>
  );
}
