"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { logout } from "@/lib/api";
import { canSpeak, isSpeechEnabled, writeSpeechEnabled } from "@/lib/speech";
import type { ThemePreference } from "@/lib/theme";
import { useTheme } from "@/components/theme/ThemeProvider";
import { Button } from "@/components/ui/Button";

const THEME_OPTIONS: { id: ThemePreference; label: string }[] = [
  { id: "light", label: "Light" },
  { id: "dark", label: "Dark" },
  { id: "system", label: "System" },
];

export default function SettingsPage() {
  const router = useRouter();
  const { preference, setPreference } = useTheme();
  const [speechOn, setSpeechOn] = useState(true);
  const [speechSupported, setSpeechSupported] = useState(true);

  useEffect(() => {
    setSpeechOn(isSpeechEnabled(window.localStorage));
    setSpeechSupported(canSpeak(window.speechSynthesis));
  }, []);

  const signOut = async () => {
    await logout();
    router.push("/login");
    router.refresh();
  };

  const toggleSpeech = () => {
    const next = !speechOn;
    writeSpeechEnabled(window.localStorage, next);
    setSpeechOn(next);
  };

  return (
    <div className="page">
      <h1>Settings</h1>
      <ul className="settings-list">
        <li className="card">
          <div className="settings-row-title">Appearance</div>
          <div className="segmented" role="radiogroup" aria-label="Theme">
            {THEME_OPTIONS.map((option) => (
              <button
                key={option.id}
                type="button"
                role="radio"
                aria-checked={preference === option.id}
                className={preference === option.id ? "is-active" : undefined}
                onClick={() => setPreference(option.id)}
              >
                {option.label}
              </button>
            ))}
          </div>
        </li>
        <li className="card">
          <div className="settings-row-title">Spoken text</div>
          <p className="settings-row-detail">
            {speechSupported
              ? "Play exercise prompts with your browser’s speech synthesis. Answers are never spoken."
              : "This browser does not support speech synthesis."}
          </p>
          <Button type="button" variant="secondary" disabled={!speechSupported} onClick={toggleSpeech}>
            {speechOn ? "Spoken text on" : "Spoken text off"}
          </Button>
        </li>
        <li className="card">
          <div className="settings-row-title">Profile</div>
          <p className="settings-row-detail">Name, email, and password — coming soon.</p>
        </li>
        <li className="card">
          <div className="settings-row-title">Notifications</div>
          <p className="settings-row-detail">Streak reminders — coming soon.</p>
        </li>
      </ul>
      <div style={{ marginTop: 32 }}>
        <Button type="button" variant="secondary" onClick={() => void signOut()}>
          Log out
        </Button>
      </div>
    </div>
  );
}
