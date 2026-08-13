interface ProgressBarProps {
  /** 0..1 */
  value: number;
  color?: string;
  height?: number;
}

export function ProgressBar({ value, color = "var(--duo-green)", height = 16 }: ProgressBarProps) {
  const clamped = Math.max(0, Math.min(1, value));
  return (
    <div
      role="progressbar"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(clamped * 100)}
      className="progress-track"
      style={{ height, borderRadius: height / 2 }}
    >
      <div
        className="progress-fill"
        style={{
          width: `${clamped * 100}%`,
          background: color,
          borderRadius: height / 2,
        }}
      />
    </div>
  );
}
