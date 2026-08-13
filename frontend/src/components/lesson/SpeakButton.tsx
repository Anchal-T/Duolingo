"use client";

import { useEffect, useState } from "react";

import { canSpeak, isSpeechEnabled, speak } from "@/lib/speech";
import { SpeakerIcon } from "@/components/ui/icons";

export function SpeakButton({ text, locale }: { text: string; locale?: string | null }) {
  const [ready, setReady] = useState(false);

  useEffect(() => {
    setReady(canSpeak(window.speechSynthesis) && isSpeechEnabled(window.localStorage));
  }, []);

  if (!ready || !text.trim()) return null;

  return (
    <button
      type="button"
      className="speak-btn"
      aria-label="Play audio"
      onClick={() => speak(text, locale ?? "en-US")}
    >
      <SpeakerIcon size={20} />
    </button>
  );
}
