"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ComponentType } from "react";

import { HomeIcon, ProfileIcon, ShopIcon, TrophyIcon } from "@/components/ui/icons";

const ITEMS: {
  href: string;
  label: string;
  color: string;
  Icon: ComponentType<{ size?: number; color?: string }>;
}[] = [
  { href: "/learn", label: "Learn", color: "var(--duo-green)", Icon: HomeIcon },
  { href: "/leaderboard", label: "Leaderboards", color: "var(--duo-orange)", Icon: TrophyIcon },
  { href: "/profile", label: "Profile", color: "var(--duo-red)", Icon: ProfileIcon },
  { href: "/shop", label: "Shop", color: "var(--duo-pink)", Icon: ShopIcon },
];

function isActive(pathname: string, href: string) {
  return pathname === href || pathname.startsWith(`${href}/`);
}

export function SideNav() {
  const pathname = usePathname();
  return (
    <nav className="side-nav" aria-label="Primary">
      <Link href="/learn" className="side-logo">
        duolingo
      </Link>
      {ITEMS.map(({ href, label, color, Icon }) => {
        const active = isActive(pathname, href);
        return (
          <Link
            key={href}
            href={href}
            className="nav-item"
            aria-current={active ? "page" : undefined}
            style={active ? { color } : undefined}
          >
            <Icon size={32} color={active ? color : "var(--duo-text-light)"} />
            {label}
          </Link>
        );
      })}
    </nav>
  );
}

export function BottomNav() {
  const pathname = usePathname();
  return (
    <nav className="bottom-nav" aria-label="Primary">
      {ITEMS.map(({ href, label, color, Icon }) => {
        const active = isActive(pathname, href);
        return (
          <Link
            key={href}
            href={href}
            className="nav-item"
            aria-current={active ? "page" : undefined}
            style={active ? { color } : undefined}
          >
            <Icon size={26} color={active ? color : "var(--duo-text-light)"} />
            {label}
          </Link>
        );
      })}
    </nav>
  );
}
