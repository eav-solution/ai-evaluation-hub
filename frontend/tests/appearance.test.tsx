import {fireEvent, render, screen} from "@testing-library/react";
import {beforeEach, expect, test} from "vitest";

import {AppearancePanel} from "@/components/AppearancePanel";
import {ACCENTS, APPEARANCE_SCRIPT, applyAppearance} from "@/lib/appearance";

const root = document.documentElement;

beforeEach(() => {
  localStorage.clear();
  root.removeAttribute("data-theme");
  root.removeAttribute("style");
});

test("with nothing stored the page follows the system and uses indigo", () => {
  applyAppearance();
  expect(root.dataset.theme).toBeUndefined();
  expect(root.style.getPropertyValue("--primary")).toBe(ACCENTS.indigo[0]);
  expect(root.style.getPropertyValue("--on-primary")).toBe("#fff");
});

test("stored theme and preset accent are applied", () => {
  localStorage.setItem("evalhub_theme", "dark");
  localStorage.setItem("evalhub_accent", "amber");
  applyAppearance();
  expect(root.dataset.theme).toBe("dark");
  expect(root.style.getPropertyValue("--primary")).toBe(ACCENTS.amber[0]);
  expect(root.style.getPropertyValue("--on-primary")).toBe(ACCENTS.amber[1]);
});

test("a custom hue wraps into 0..359", () => {
  localStorage.setItem("evalhub_accent", "custom:400");
  applyAppearance();
  expect(root.style.getPropertyValue("--primary")).toBe("oklch(0.58 0.19 40)");
});

test.each(["constructor", "custom:abc", "custom:-5", "<script>", ""])(
  "unrecognised stored values fall back to the defaults: %s",
  (junk) => {
    root.dataset.theme = "dark";
    localStorage.setItem("evalhub_theme", junk);
    localStorage.setItem("evalhub_accent", junk);
    applyAppearance();
    expect(root.dataset.theme).toBeUndefined();
    expect(root.style.getPropertyValue("--primary")).toBe(ACCENTS.indigo[0]);
  },
);

test("the pre-paint script is self-contained and applies the stored choice", () => {
  localStorage.setItem("evalhub_theme", "light");
  localStorage.setItem("evalhub_accent", "teal");
  new Function(APPEARANCE_SCRIPT)();
  expect(root.dataset.theme).toBe("light");
  expect(root.style.getPropertyValue("--primary")).toBe(ACCENTS.teal[0]);
});

test("the panel saves and applies theme, preset, custom hue and reset", () => {
  render(<AppearancePanel />);
  expect(screen.getByRole("radio", {name: "System"})).toBeChecked();
  expect(screen.getByRole("button", {name: "Indigo"})).toHaveAttribute("aria-pressed", "true");

  fireEvent.click(screen.getByRole("radio", {name: "Dark"}));
  expect(localStorage.getItem("evalhub_theme")).toBe("dark");
  expect(root.dataset.theme).toBe("dark");

  fireEvent.click(screen.getByRole("button", {name: "Pink"}));
  expect(localStorage.getItem("evalhub_accent")).toBe("pink");
  expect(root.style.getPropertyValue("--primary")).toBe(ACCENTS.pink[0]);
  expect(screen.getByRole("button", {name: "Pink"})).toHaveAttribute("aria-pressed", "true");

  fireEvent.change(screen.getByRole("slider", {name: "Custom hue"}), {target: {value: "120"}});
  expect(localStorage.getItem("evalhub_accent")).toBe("custom:120");
  expect(screen.getByRole("button", {name: "Pink"})).toHaveAttribute("aria-pressed", "false");

  fireEvent.click(screen.getByRole("button", {name: "Reset appearance"}));
  expect(localStorage.getItem("evalhub_theme")).toBeNull();
  expect(localStorage.getItem("evalhub_accent")).toBeNull();
  expect(root.dataset.theme).toBeUndefined();
  expect(screen.getByRole("radio", {name: "System"})).toBeChecked();
});

test("the panel opens on the stored choice", () => {
  localStorage.setItem("evalhub_theme", "light");
  localStorage.setItem("evalhub_accent", "custom:200");
  render(<AppearancePanel />);
  expect(screen.getByRole("radio", {name: "Light"})).toBeChecked();
  expect(screen.getByRole("slider", {name: "Custom hue"})).toHaveValue("200");
});
