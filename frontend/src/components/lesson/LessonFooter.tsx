"use client";

import { useEffect } from "react";

import { Button } from "@/components/ui/Button";

interface LessonFooterProps {
  disabled: boolean;
  label?: string;
  onCheck: () => void;
}

export function LessonFooter({ disabled, label = "Check", onCheck }: LessonFooterProps) {
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key !== "Enter" || disabled) return;
      const target = event.target as HTMLElement | null;
      if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA")) return;
      event.preventDefault();
      onCheck();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [disabled, onCheck]);

  return (
    <div className="lesson-footer">
      <div className="lesson-footer-inner">
        <Button className="lesson-check" disabled={disabled} onClick={onCheck}>
          {label}
        </Button>
      </div>
    </div>
  );
}
