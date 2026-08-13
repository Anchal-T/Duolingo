import type { ButtonHTMLAttributes } from "react";

type Variant = "primary" | "secondary" | "danger" | "correct" | "wrong" | "legendary";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
}

const VARIANT_CLASS: Record<Variant, string> = {
  primary: "btn btn-primary",
  secondary: "btn btn-secondary",
  danger: "btn btn-danger",
  correct: "btn btn-correct",
  wrong: "btn btn-wrong",
  legendary: "btn btn-legendary",
};

export function Button({ variant = "primary", className, ...props }: ButtonProps) {
  return (
    <button
      className={`${VARIANT_CLASS[variant]}${className ? ` ${className}` : ""}`}
      {...props}
    />
  );
}
