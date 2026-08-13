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
      <path fill={color} d="M12 2 5 21l7-6 7 6L12 2z" />
    </svg>
  );
}

export function HeartIcon({
  size = 20,
  color = "var(--duo-red)",
  filled = true,
}: IconProps & { filled?: boolean }) {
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
      <path fill={color} d="M6 3h12l4 6-10 12L2 9l4-6zm1 6 5 8 5-8H7z" />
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

export function GearIcon({ size = 20, color = "var(--duo-text-light)" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill={color}
        d="M19.14 12.94c.04-.31.06-.63.06-.94s-.02-.63-.06-.94l2.03-1.58a.5.5 0 0 0 .12-.64l-1.92-3.32a.5.5 0 0 0-.6-.22l-2.39.96a7.2 7.2 0 0 0-1.63-.94l-.36-2.54A.5.5 0 0 0 13.9 2h-3.8a.5.5 0 0 0-.49.42l-.36 2.54c-.59.24-1.13.55-1.63.94l-2.39-.96a.5.5 0 0 0-.6.22L2.81 8.84a.5.5 0 0 0 .12.64L4.96 11c-.04.31-.06.63-.06.94s.02.63.06.94l-2.03 1.58a.5.5 0 0 0-.12.64l1.92 3.32c.13.23.4.32.64.22l2.39-.96c.5.39 1.04.7 1.63.94l.36 2.54c.05.24.26.42.49.42h3.8c.24 0 .44-.18.49-.42l.36-2.54c.59-.24 1.13-.55 1.63-.94l2.39.96c.23.1.51 0 .64-.22l1.92-3.32a.5.5 0 0 0-.12-.64l-2.03-1.58zM12 15.6A3.6 3.6 0 1 1 12 8.4a3.6 3.6 0 0 1 0 7.2z"
      />
    </svg>
  );
}

export function HomeIcon({ size = 22, color = "currentColor" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path fill={color} d="M12 3 3 10.5V21h6v-6h6v6h6V10.5L12 3z" />
    </svg>
  );
}

export function TrophyIcon({ size = 22, color = "currentColor" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill={color}
        d="M6 4h12v2h3v3a6 6 0 0 1-5 5.9A5 5 0 0 1 13 18.9V20h3v2H8v-2h3v-1.1A5 5 0 0 1 8 14.9 6 6 0 0 1 3 9V6h3V4zm12 4V6h-2v5.2A4 4 0 0 0 18 8zM6 6H4v3a4 4 0 0 0 2 3.2V6z"
      />
    </svg>
  );
}

export function ShopIcon({ size = 22, color = "currentColor" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill={color}
        d="M7 4h10l1 4h3v2h-1.1l-1.6 9H5.7L4.1 10H3V8h3l1-4zm1.2 2L7.5 8h9l-.7-2H8.2zM7.4 20l.9-6h7.4l.9 6H7.4z"
      />
    </svg>
  );
}

export function ProfileIcon({ size = 22, color = "currentColor" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill={color}
        d="M12 12a4 4 0 1 0-4-4 4 4 0 0 0 4 4zm0 2c-4 0-8 2-8 5v1h16v-1c0-3-4-5-8-5z"
      />
    </svg>
  );
}

export function SpeakerIcon({ size = 22, color = "currentColor" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill={color}
        d="M3 9v6h4l5 4V5L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8.3v7.4A4.5 4.5 0 0 0 16.5 12zM14 3.2v2.1a7.5 7.5 0 0 1 0 13.4v2.1a9.5 9.5 0 0 0 0-17.6z"
      />
    </svg>
  );
}
