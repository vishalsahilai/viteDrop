"use client";

import { useSyncExternalStore } from "react";
import { Moon, Sun } from "lucide-react";

type Theme = "dark" | "light";
const storageKey = "vitadrop-theme";
function snapshot(): Theme {
  return document.documentElement.dataset.theme === "light" ? "light" : "dark";
}
function subscribe(callback: () => void) {
  const sync = (event: StorageEvent) => {
    if (event.key !== storageKey) return;
    document.documentElement.dataset.theme =
      event.newValue === "light" ? "light" : "dark";
    callback();
  };
  window.addEventListener("vitadrop-theme-change", callback);
  window.addEventListener("storage", sync);
  return () => {
    window.removeEventListener("vitadrop-theme-change", callback);
    window.removeEventListener("storage", sync);
  };
}
export function ThemeToggle() {
  const theme = useSyncExternalStore(
    subscribe,
    snapshot,
    () => "dark" as Theme,
  );
  const label =
    theme === "dark" ? "Switch to light theme" : "Switch to dark theme";
  return (
    <button
      className="theme-toggle"
      type="button"
      aria-label={label}
      title={label}
      onClick={() => {
        const next = snapshot() === "dark" ? "light" : "dark";
        document.documentElement.dataset.theme = next;
        try {
          localStorage.setItem(storageKey, next);
        } catch {
          /* Theme still works when storage is unavailable. */
        }
        window.dispatchEvent(new Event("vitadrop-theme-change"));
      }}
    >
      {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
    </button>
  );
}
