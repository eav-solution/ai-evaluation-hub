"use client";

import {useEffect, useRef, useState} from "react";

export function SearchableSelect({
  options,
  value,
  onChange,
  placeholder,
  disabled,
}: {
  options: string[];
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  disabled?: boolean;
}) {
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const closeWhenOutside = (event: PointerEvent) => {
      if (!rootRef.current?.contains(event.target as Node)) setOpen(false);
    };
    const closeOnEscape = (event: KeyboardEvent) => {
      if (event.key === "Escape") setOpen(false);
    };
    document.addEventListener("pointerdown", closeWhenOutside);
    document.addEventListener("keydown", closeOnEscape);
    return () => {
      document.removeEventListener("pointerdown", closeWhenOutside);
      document.removeEventListener("keydown", closeOnEscape);
    };
  }, [open]);

  const filtered = query
    ? options.filter((option) => option.toLowerCase().includes(query.toLowerCase()))
    : options;
  // The list only suggests: any model ID the provider accepts can be typed in.
  const typed = query.trim();
  const choices = typed && !options.includes(typed) ? [...filtered, typed] : filtered;
  const choose = (option: string) => {
    onChange(option);
    setOpen(false);
  };
  return (
    <div className="searchable-select" ref={rootRef}>
      <button
        type="button"
        className="searchable-trigger"
        aria-expanded={open}
        aria-haspopup="listbox"
        disabled={disabled}
        onClick={() => {
          if (!open) setQuery("");
          setOpen(!open);
        }}
      >
        <span>{value || placeholder || "Select model"}</span>
        <span aria-hidden="true">⌄</span>
      </button>
      {open && <div className="searchable-menu">
        <input
          autoFocus
          type="search"
          role="searchbox"
          aria-label="Search models"
          value={query}
          placeholder="Search or type a model ID"
          onChange={(event) => setQuery(event.target.value)}
          onKeyDown={(event) => {
            // Enter picks the first match instead of submitting the surrounding form.
            if (event.key !== "Enter") return;
            event.preventDefault();
            if (choices[0]) choose(choices[0]);
          }}
        />
        {choices.length > 0 ? (
          <ul className="searchable-options" role="listbox">
            {choices.map((option) => (
              <li
                key={option}
                role="option"
                aria-selected={option === value}
                tabIndex={0}
                onClick={() => choose(option)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" || event.key === " ") {
                    event.preventDefault();
                    choose(option);
                  }
                }}
              >
                {option === typed && !filtered.includes(option) ? `Use “${option}”` : option}
              </li>
            ))}
          </ul>
        ) : <p className="searchable-empty">No suggestions; type a model ID</p>}
      </div>}
    </div>
  );
}
