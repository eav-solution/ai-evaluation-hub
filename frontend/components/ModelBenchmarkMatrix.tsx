"use client";

import type {ReactNode} from "react";

import type {DetailSelection} from "@/components/ModelBenchmarkDetails";
import {
  formatContextWindow,
  formatTokenPrice,
  TIERS,
  type ModelRecord,
  type ProviderRecord,
  type TokenPrice,
} from "@/lib/model-benchmarks";

const columnCount = 10;

export function ModelSpecsTable({
  current,
  older,
  providers,
  onSelectModel,
}: {
  current: ModelRecord[];
  older: Array<{year: string; models: ModelRecord[]}>;
  providers: ProviderRecord[];
  onSelectModel: (selection: Extract<DetailSelection, {kind: "model"}>) => void;
}): ReactNode {
  const providerById = new Map(providers.map((provider) => [provider.id, provider]));
  const renderRow = (model: ModelRecord) => {
    const provider = providerById.get(model.provider_id) ?? unknownProvider(model.provider_id);
    return (
      <tr key={model.id}>
        <th scope="row">
          <button
            type="button"
            className="model-benchmark-model-button"
            aria-label={`View details for ${model.display_name}`}
            onClick={() => onSelectModel({kind: "model", model, provider})}
          >
            {model.display_name}
          </button>
          <span>{provider.display_name}</span>
          {model.pricing.bands.length > 1 && <span>Additional pricing bands available</span>}
        </th>
        <SpecificationCells model={model} />
      </tr>
    );
  };

  return (
    <div className="model-benchmark-matrix">
      <table>
        <thead>
          <tr>
            <th scope="col">Model</th>
            <SpecificationHeaders />
          </tr>
        </thead>
        <tbody>
          {current.map(renderRow)}
          {older.map((group) => [
            <tr key={`year-${group.year}`} className="model-benchmark-year-row">
              <th scope="rowgroup" colSpan={columnCount}>{group.year}</th>
            </tr>,
            ...group.models.map(renderRow),
          ])}
        </tbody>
      </table>
    </div>
  );
}

function SpecificationHeaders() {
  return <>
    <th scope="col">Tier</th>
    <th scope="col">Release date</th>
    <th scope="col">Context window</th>
    <th scope="col">Input modalities</th>
    <th scope="col">Output modalities</th>
    <th scope="col">Weights</th>
    <th scope="col">Input</th>
    <th scope="col">Cached input</th>
    <th scope="col">Output</th>
  </>;
}

function SpecificationCells({model}: {model: ModelRecord}) {
  const baseBand = model.pricing.bands.find((band) => band.is_base);
  return <>
    <td>{TIERS[model.tier].name}</td>
    <td>{model.release_date}</td>
    <td>{formatContextWindow(model.context_window_tokens)}</td>
    <td>{formatModalities(model.input_modalities)}</td>
    <td>{formatModalities(model.output_modalities)}</td>
    <td>{formatWeights(model.weights_status)}</td>
    <td>{formatTokenPrice(baseBand?.input ?? unavailablePrice(model))}</td>
    <td>{formatTokenPrice(baseBand?.cached_input ?? unavailablePrice(model))}</td>
    <td>{formatTokenPrice(baseBand?.output ?? unavailablePrice(model))}</td>
  </>;
}

function unavailablePrice(model: ModelRecord): TokenPrice {
  return {
    status: model.pricing.status,
    usd_per_million: null,
    source_amount_per_million: null,
    source_currency: null,
  };
}

function unknownProvider(providerId: string): ProviderRecord {
  return {id: providerId, display_name: "Not reported", website: ""};
}

function formatWeights(weights: ModelRecord["weights_status"]): string {
  return weights === "open_weight" ? "Open weights" : "Closed weights";
}

function formatModalities(modalities: ModelRecord["input_modalities"]): string {
  return modalities.map((modality) => modality[0].toUpperCase() + modality.slice(1)).join(", ");
}
