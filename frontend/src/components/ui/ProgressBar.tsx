interface ProgressBarProps {
  /** 0..1 */
  value: number;
  color?: string;
  height?: number;
}

export function ProgressBar({ value, color = "var(--duo-green)", height = 14 }: ProgressBarProps) {
  const clamped = Math.max(0, Math.min(1, value));
  return (
    <div
      role="progressbar"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(clamped * 100)}
      style={{
        height,
        borderRadius: height / 2,
        background: "var(--duo-border)",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          height: "100%",
          width: `${clamped * 100}%`,
          background: color,
          transition: "width 0.4s ease",
        }}
      />
    </div>
  );
}
