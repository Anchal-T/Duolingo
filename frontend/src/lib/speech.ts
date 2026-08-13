export const SPEECH_STORAGE_KEY = "duo-speech-enabled";

export function isSpeechEnabled(storage: Pick<Storage, "getItem"> | null): boolean {
  return storage?.getItem(SPEECH_STORAGE_KEY) !== "off";
}

export function writeSpeechEnabled(storage: Pick<Storage, "setItem">, enabled: boolean): void {
  storage.setItem(SPEECH_STORAGE_KEY, enabled ? "on" : "off");
}

export function canSpeak(synth: { speak?: unknown } | null | undefined): boolean {
  return Boolean(synth && typeof synth.speak === "function");
}

export function pickVoice(
  voices: ReadonlyArray<{ lang: string; name: string }>,
  locale: string,
): { lang: string; name: string } | null {
  const exact = voices.find((voice) => voice.lang === locale);
  if (exact) return exact;
  const prefix = locale.slice(0, 2).toLowerCase();
  return voices.find((voice) => voice.lang.toLowerCase().startsWith(prefix)) ?? null;
}

let pendingSpeak: number | null = null;
let voicesWaiter: (() => void) | null = null;

function clearPendingSpeak(): void {
  if (pendingSpeak !== null) {
    window.clearTimeout(pendingSpeak);
    pendingSpeak = null;
  }
  if (voicesWaiter && typeof window !== "undefined") {
    window.speechSynthesis.removeEventListener("voiceschanged", voicesWaiter);
    voicesWaiter = null;
  }
}

function queueUtterance(text: string, locale: string): void {
  const synth = window.speechSynthesis;
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = locale;
  const preferred = pickVoice(synth.getVoices(), locale);
  if (preferred) {
    // Assign by name/lang so we match the live SpeechSynthesisVoice instance.
    const live = synth.getVoices().find((voice) => voice.name === preferred.name && voice.lang === preferred.lang);
    if (live) utterance.voice = live;
  }
  synth.speak(utterance);
  // Chromium often leaves the engine paused after cancel().
  if (synth.paused) synth.resume();
}

/**
 * Speak prompt text. Chromium drops utterances that follow cancel() too quickly,
 * and voices load asynchronously — both are handled here.
 */
export function speak(text: string, locale = "en-US"): boolean {
  if (typeof window === "undefined") return false;
  if (!canSpeak(window.speechSynthesis) || !isSpeechEnabled(window.localStorage)) return false;
  const trimmed = text.trim();
  if (!trimmed) return false;

  clearPendingSpeak();
  window.speechSynthesis.cancel();

  const run = () => {
    pendingSpeak = null;
    queueUtterance(trimmed, locale);
  };

  // Chrome needs a beat after cancel(); also wait if voices have not loaded yet.
  if (window.speechSynthesis.getVoices().length === 0) {
    voicesWaiter = () => {
      if (voicesWaiter) {
        window.speechSynthesis.removeEventListener("voiceschanged", voicesWaiter);
        voicesWaiter = null;
      }
      clearPendingSpeak();
      pendingSpeak = window.setTimeout(run, 40);
    };
    window.speechSynthesis.addEventListener("voiceschanged", voicesWaiter);
    window.speechSynthesis.getVoices();
    pendingSpeak = window.setTimeout(run, 250);
  } else {
    pendingSpeak = window.setTimeout(run, 40);
  }
  return true;
}

export function stopSpeech(): void {
  if (typeof window === "undefined") return;
  clearPendingSpeak();
  if (!canSpeak(window.speechSynthesis)) return;
  window.speechSynthesis.cancel();
}

export function hasSpeechVoices(): boolean {
  if (typeof window === "undefined" || !canSpeak(window.speechSynthesis)) return false;
  return window.speechSynthesis.getVoices().length > 0;
}
