interface IconProps {
  size?: number;
  color?: string;
}

export function FlameIcon({ size = 20, color = "var(--duo-orange)" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill={color}
        d="M12 2c.5 4.5-2.5 5.5-4.5 8-1.6 2-2 4.6-.8 6.6C8 18.5 9.9 20 12 20s4-1.5 5.3-3.4c1.2-2 .8-4.6-.8-6.6-2-2.5-5-3.5-4.5-8z"
      />
    </svg>
  );
}

export function XpIcon({ size = 20, color = "var(--duo-blue)" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill={color}
        d="M12 2 5 21l7-6 7 6L12 2z"
      />
    </svg>
  );
}

export function HeartIcon({ size = 20, color = "var(--duo-red)", filled = true }: IconProps & { filled?: boolean }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill={filled ? color : "none"}
        stroke={color}
        strokeWidth={2}
        d="M12 21s-8-4.5-8-10a4.5 4.5 0 0 1 8-3 4.5 4.5 0 0 1 8 3c0 5.5-8 10-8 10z"
      />
    </svg>
  );
}

export function GemIcon({ size = 20, color = "var(--duo-blue)" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill={color}
        d="M6 3h12l4 6-10 12L2 9l4-6zm1 6 5 8 5-8H7z"
      />
    </svg>
  );
}

export function StarIcon({ size = 20, color = "var(--duo-yellow)" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill={color}
        d="M12 2.5 15 9l7 .6-5.3 4.7 1.6 6.9L12 17.7 5.7 21.2l1.6-6.9L2 9.6 9 9l3-6.5z"
      />
    </svg>
  );
}
