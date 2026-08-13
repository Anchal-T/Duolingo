"use client";

import { useEffect, useState } from "react";

import { canSpeak, hasSpeechVoices, isSpeechEnabled, speak } from "@/lib/speech";
import { useToast } from "@/components/ui/Toast";
import { SpeakerIcon } from "@/components/ui/icons";

export function SpeakButton({ text, locale }: { text: string; locale?: string | null }) {
  const { showToast } = useToast();
  const [supported, setSupported] = useState(false);
  const [voicesReady, setVoicesReady] = useState(false);

  useEffect(() => {
    if (!canSpeak(window.speechSynthesis)) return;
    setSupported(true);
    const refresh = () => setVoicesReady(hasSpeechVoices());
    refresh();
    window.speechSynthesis.addEventListener("voiceschanged", refresh);
    // Kick Chromium into loading the voice list.
    window.speechSynthesis.getVoices();
    return () => window.speechSynthesis.removeEventListener("voiceschanged", refresh);
  }, []);

  if (!supported || !text.trim()) return null;

  const onClick = () => {
    if (!isSpeechEnabled(window.localStorage)) {
      showToast("Spoken text is off in Settings", "info");
      return;
    }
    if (!voicesReady && !hasSpeechVoices()) {
      showToast("No system voices found for this browser", "danger");
      return;
    }
    const started = speak(text, locale ?? "en-US");
    if (!started) showToast("Could not play audio", "danger");
  };

  return (
    <button type="button" className="speak-btn" aria-label="Play audio" onClick={onClick}>
      <SpeakerIcon size={20} />
    </button>
  );
}
