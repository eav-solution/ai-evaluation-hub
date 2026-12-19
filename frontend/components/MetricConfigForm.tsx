"use client";

import {useId, useState} from "react";

import type {Metric} from "@/lib/types";

type SchemaProperty = {
  type?: string;
  title?: string;
  description?: string;
  minimum?: number;
  maximum?: number;
  exclusiveMinimum?: number;
  exclusiveMaximum?: number;
  enum?: string[];
  items?: SchemaProperty;
  anyOf?: SchemaProperty[];
};

function resolvedProperty(property: SchemaProperty): SchemaProperty {
  if (property.type) return property;
  const concrete = property.anyOf?.find((option) => option.type !== "null");
  return concrete ? {...property, ...concrete, anyOf: property.anyOf} : property;
}

function fieldLabel(name: string, property: SchemaProperty) {
  return property.title ?? name.replaceAll("_", " ").replace(/^./, (value) => value.toUpperCase());
}

// The same bounds the backend enforces, so a bad number is caught before a 422.
function numberError(value: number, property: SchemaProperty): string | undefined {
  if (property.type === "integer" && !Number.isInteger(value)) return "Enter a whole number.";
  if (property.minimum !== undefined && value < property.minimum) return `Enter ${property.minimum} or more.`;
  if (property.exclusiveMinimum !== undefined && value <= property.exclusiveMinimum)
    return `Enter more than ${property.exclusiveMinimum}.`;
  if (property.maximum !== undefined && value > property.maximum) return `Enter ${property.maximum} or less.`;
  if (property.exclusiveMaximum !== undefined && value >= property.exclusiveMaximum)
    return `Enter less than ${property.exclusiveMaximum}.`;
  return undefined;
}

export function MetricConfigForm({
  metric,
  value,
  onChange,
  onValidityChange,
}: {
  metric: Metric;
  value: Record<string, unknown>;
  onChange: (value: Record<string, unknown>) => void;
  onValidityChange: (valid: boolean) => void;
}) {
  const formId = useId();
  const schema = metric.config_schema as {
    properties?: Record<string, SchemaProperty>;
  };
  const properties = schema.properties ?? {};
  const [jsonDrafts, setJsonDrafts] = useState<Record<string, string>>(() =>
    Object.fromEntries(
      Object.entries(properties)
        .filter(([, property]) => resolvedProperty(property).type === "object")
        .map(([name]) => [name, JSON.stringify(value[name] ?? {}, null, 2)]),
    ),
  );
  const [errors, setErrors] = useState<Record<string, string | undefined>>({});
  // Raw text of list fields, so typing a newline is not trimmed away mid-edit.
  const [listDrafts, setListDrafts] = useState<Record<string, string>>({});

  function update(name: string, next: unknown) {
    onChange({...value, [name]: next});
  }

  function setError(name: string, message: string | undefined) {
    const next = {...errors, [name]: message};
    setErrors(next);
    onValidityChange(!Object.values(next).some(Boolean));
  }

  return (
    <div className="metric-config-form">
      {Object.entries(properties).map(([name, rawProperty]) => {
        const property = resolvedProperty(rawProperty);
        const label = fieldLabel(name, property);
        const helpId = `${formId}-${name}-help`;
        // aria-label keeps the field's name to its label; the help is its description.
        const described = {
          "aria-label": label,
          "aria-describedby": property.description ? helpId : undefined,
        };
        const help = property.description && (
          <small id={helpId} className="muted">
            {property.description}
          </small>
        );
        const error = errors[name] && <span className="config-error">{errors[name]}</span>;
        if (property.type === "boolean") {
          return (
            <label className="config-checkbox" key={name}>
              <input
                type="checkbox"
                {...described}
                checked={Boolean(value[name])}
                onChange={(event) => update(name, event.target.checked)}
              />
              {label}
              {help}
            </label>
          );
        }
        if (property.type === "number" || property.type === "integer") {
          return (
            <label key={name}>
              {label}
              <input
                type="number"
                {...described}
                min={property.minimum ?? property.exclusiveMinimum}
                max={property.maximum ?? property.exclusiveMaximum}
                step={property.type === "integer" ? 1 : "any"}
                value={value[name] === undefined || value[name] === null ? "" : String(value[name])}
                onChange={(event) => {
                  const next = event.target.value === "" ? undefined : Number(event.target.value);
                  setError(name, next === undefined ? undefined : numberError(next, property));
                  update(name, next);
                }}
              />
              {help}
              {error}
            </label>
          );
        }
        if (property.enum) {
          return (
            <label key={name}>
              {label}
              <select
                {...described}
                value={String(value[name] ?? property.enum[0])}
                onChange={(event) => update(name, event.target.value)}
              >
                {property.enum.map((option) => (
                  <option key={option} value={option}>
                    {option}
                  </option>
                ))}
              </select>
              {help}
            </label>
          );
        }
        if (property.type === "array" && property.items?.enum) {
          return (
            <label key={name}>
              {label}
              <select
                multiple
                {...described}
                value={(value[name] as string[] | undefined) ?? []}
                onChange={(event) =>
                  update(
                    name,
                    Array.from(event.target.selectedOptions, (option) => option.value),
                  )
                }
              >
                {property.items.enum.map((option) => (
                  <option key={option} value={option}>
                    {option}
                  </option>
                ))}
              </select>
              {help}
            </label>
          );
        }
        if (property.type === "array") {
          return (
            <label key={name}>
              {label}
              <textarea
                {...described}
                value={listDrafts[name] ?? ((value[name] as string[] | undefined) ?? []).join("\n")}
                onChange={(event) => {
                  const draft = event.target.value;
                  setListDrafts((current) => ({...current, [name]: draft}));
                  update(
                    name,
                    draft
                      .split("\n")
                      .map((item) => item.trim())
                      .filter(Boolean),
                  );
                }}
              />
              {help}
            </label>
          );
        }
        if (property.type === "object") {
          return (
            <label key={name}>
              {label} <small>Advanced JSON</small>
              <textarea
                {...described}
                aria-label={`${label} Advanced JSON`}
                value={jsonDrafts[name] ?? "{}"}
                onChange={(event) => {
                  const draft = event.target.value;
                  setJsonDrafts((current) => ({...current, [name]: draft}));
                  try {
                    const parsed = JSON.parse(draft);
                    setError(name, undefined);
                    update(name, parsed);
                  } catch {
                    setError(name, "Enter valid JSON.");
                  }
                }}
              />
              {help}
              {error}
            </label>
          );
        }
        return (
          <label key={name}>
            {label}
            <input
              {...described}
              value={String(value[name] ?? "")}
              // Cleared: leave the field out so the backend default or its
              // own "required" message applies, not a 422 for "".
              onChange={(event) => update(name, event.target.value === "" ? undefined : event.target.value)}
            />
            {help}
          </label>
        );
      })}
    </div>
  );
}
