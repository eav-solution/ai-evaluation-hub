export const THEME_KEY = "evalhub_theme";
export const ACCENT_KEY = "evalhub_accent";

/** Preset accents: [fill colour, text colour on that fill]. */
export const ACCENTS: Record<string, [string, string]> = {
  indigo: ["#5d5be0", "#fff"],
  blue: ["#3b82f6", "#fff"],
  amber: ["#e8a23a", "#1e293b"],
  green: ["#16a34a", "#fff"],
  teal: ["#0d9488", "#fff"],
  purple: ["#8b5cf6", "#fff"],
  pink: ["#ec4899", "#fff"],
};

export type ThemeMode = "system" | "light" | "dark";

/**
 * Reads the stored choice and puts it on <html>: `data-theme` (absent means
 * follow the system) and the two accent variables every other colour derives
 * from in globals.css. Also runs as text before first paint, so it must not
 * reference anything outside its own body.
 */
function apply(accents: Record<string, [string, string]>) {
  var root = document.documentElement;
  var theme = null;
  var accent = null;
  try {
    theme = localStorage.getItem("evalhub_theme");
    accent = localStorage.getItem("evalhub_accent");
  } catch (error) {
    // Storage blocked: defaults apply.
  }
  if (theme === "light" || theme === "dark") root.setAttribute("data-theme", theme);
  else root.removeAttribute("data-theme");
  var hue = /^custom:(\d{1,3})$/.exec(accent || "");
  var pair = hue
    ? ["oklch(0.58 0.19 " + (Number(hue[1]) % 360) + ")", "#fff"]
    : Object.prototype.hasOwnProperty.call(accents, accent || "")
      ? accents[accent as string]
      : accents.indigo;
  root.style.setProperty("--primary", pair[0]);
  root.style.setProperty("--on-primary", pair[1]);
}

export function applyAppearance() {
  apply(ACCENTS);
}

export const APPEARANCE_SCRIPT = `(${apply.toString()})(${JSON.stringify(ACCENTS)})`;

export function storedAppearance(): {theme: ThemeMode; accent: string} {
  const theme = localStorage.getItem(THEME_KEY);
  const accent = localStorage.getItem(ACCENT_KEY) ?? "";
  return {
    theme: theme === "light" || theme === "dark" ? theme : "system",
    accent: accent in ACCENTS || /^custom:\d{1,3}$/.test(accent) ? accent : "indigo",
  };
}

export function saveAppearance(theme: ThemeMode, accent: string) {
  if (theme === "system") localStorage.removeItem(THEME_KEY);
  else localStorage.setItem(THEME_KEY, theme);
  if (accent === "indigo") localStorage.removeItem(ACCENT_KEY);
  else localStorage.setItem(ACCENT_KEY, accent);
  applyAppearance();
}
