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

export function speak(text: string, locale = "en-US"): void {
  if (typeof window === "undefined") return;
  if (!canSpeak(window.speechSynthesis) || !isSpeechEnabled(window.localStorage)) return;
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = locale;
  window.speechSynthesis.speak(utterance);
}

export function stopSpeech(): void {
  if (typeof window === "undefined") return;
  if (!canSpeak(window.speechSynthesis)) return;
  window.speechSynthesis.cancel();
}
