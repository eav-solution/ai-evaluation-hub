"use client";

import {useEffect, useState} from "react";

import {ACCENTS, saveAppearance, storedAppearance, type ThemeMode} from "@/lib/appearance";

const THEMES: [ThemeMode, string][] = [["system", "System"], ["light", "Light"], ["dark", "Dark"]];

export function AppearancePanel() {
  const [theme, setTheme] = useState<ThemeMode>("system");
  const [accent, setAccent] = useState("indigo");

  useEffect(() => {
    const stored = storedAppearance();
    setTheme(stored.theme);
    setAccent(stored.accent);
  }, []);

  function change(nextTheme: ThemeMode, nextAccent: string) {
    setTheme(nextTheme);
    setAccent(nextAccent);
    saveAppearance(nextTheme, nextAccent);
  }

  const customHue = accent.startsWith("custom:") ? accent.slice(7) : "";

  return (
    <section className="panel">
      <p className="step">This browser</p>
      <h2>Appearance</h2>
      <p className="muted">Saved on this device only.</p>
      <fieldset>
        <legend>Theme</legend>
        <div className="segmented">
          {THEMES.map(([value, label]) => (
            <label key={value}>
              <input
                type="radio"
                name="theme"
                checked={theme === value}
                onChange={() => change(value, accent)}
              />
              {label}
            </label>
          ))}
        </div>
      </fieldset>
      <fieldset>
        <legend>Accent color</legend>
        <div className="accent-swatches">
          {Object.entries(ACCENTS).map(([name, [color]]) => (
            <button
              key={name}
              type="button"
              className="accent-swatch"
              style={{background: color}}
              aria-label={name[0].toUpperCase() + name.slice(1)}
              aria-pressed={accent === name}
              onClick={() => change(theme, name)}
            />
          ))}
        </div>
        <label className="accent-hue">
          Custom hue
          <input
            type="range"
            min={0}
            max={359}
            value={customHue || 0}
            data-active={customHue !== ""}
            onChange={(event) => change(theme, `custom:${event.target.value}`)}
          />
        </label>
      </fieldset>
      <button type="button" onClick={() => change("system", "indigo")}>
        Reset appearance
      </button>
    </section>
  );
}
