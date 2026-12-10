"use client";

import {useCallback, useEffect, useMemo, useRef, useState} from "react";
import type {ReactNode} from "react";

import {BenchmarkInfoModal} from "@/components/BenchmarkInfoModal";
import {ModelBenchmarkDetails, type DetailSelection} from "@/components/ModelBenchmarkDetails";
import {BenchmarkLeaderboard, TierBadge, type LeaderboardEntry} from "@/components/BenchmarkLeaderboard";
import {ModelSpecsTable} from "@/components/ModelBenchmarkMatrix";
import {api} from "@/lib/api";
import {
  benchmarksWithResults,
  filterModels,
  groupByReleaseYear,
  isArchived,
  isReviewNeeded,
  barPercent,
  blendedPrice,
  rankRows,
  releaseYear,
  sortByReleaseDateDesc,
  TIERS,
  type BenchmarkDefinition,
  type BenchmarkView,
  type ModelRecord,
  type ModelBenchmarkCatalogPayload,
  type ModelFilters,
  type ModelTier,
} from "@/lib/model-benchmarks";

const views: Array<{id: BenchmarkView; label: string}> = [
  {id: "text_code", label: "Text & Code"},
  {id: "multimodal", label: "Multimodal"},
  {id: "specs", label: "Specs & Pricing"},
];

const initialFilters: ModelFilters = {tier: "all", providerId: "all", query: ""};

export function ModelBenchmarkCatalog(): ReactNode {
  const [catalog, setCatalog] = useState<ModelBenchmarkCatalogPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [view, setView] = useState<BenchmarkView>("text_code");
  const [filters, setFilters] = useState<ModelFilters>(initialFilters);
  // "current" = current models only, "all" = current + older, a year = older models released that year only.
  const [modelSet, setModelSet] = useState("current");
  const [infoBenchmark, setInfoBenchmark] = useState<BenchmarkDefinition | null>(null);
  const [detailSelection, setDetailSelection] = useState<DetailSelection | null>(null);
  const mountedRef = useRef(true);
  const initialLoadRef = useRef(false);

  const loadCatalog = useCallback(async () => {
    if (mountedRef.current) {
      setLoading(true);
      setError("");
    }

    try {
      const nextCatalog = await api<ModelBenchmarkCatalogPayload>("/api/model-benchmarks");
      if (mountedRef.current) setCatalog(nextCatalog);
    } catch (reason) {
      if (mountedRef.current) {
        setError(reason instanceof Error ? reason.message : "Could not load model benchmarks");
      }
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    mountedRef.current = true;
    if (!initialLoadRef.current) {
      initialLoadRef.current = true;
      void loadCatalog();
    }
    return () => {
      mountedRef.current = false;
    };
  }, [loadCatalog]);

  const models = useMemo(() => {
    if (!catalog) return {current: [], older: [], olderGroups: [], shownCurrent: [], included: []};

    const filtered = filterModels(catalog.models, filters);
    const current = filtered.filter((model) => !isArchived(model));
    const older = sortByReleaseDateDesc(filtered.filter(isArchived));
    const olderGroups = groupByReleaseYear(older);
    const shownCurrent = modelSet === "current" || modelSet === "all" ? current : [];
    const shownOlder = modelSet === "current" ? [] : modelSet === "all" ? older : older.filter((model) => releaseYear(model) === modelSet);
    return {current, older, olderGroups, shownCurrent, included: [...shownCurrent, ...shownOlder]};
  }, [catalog, filters, modelSet]);

  if (loading) return <p className="notice">Loading model benchmarks…</p>;

  if (error) {
    return (
      <section className="notice error" aria-live="polite">
        <p>{error}</p>
        <button type="button" onClick={() => void loadCatalog()}>Retry</button>
      </section>
    );
  }

  if (!catalog) return null;

  const providerById = new Map(catalog.providers.map((provider) => [provider.id, provider]));
  const providerOf = (model: ModelRecord) =>
    providerById.get(model.provider_id) ?? {id: model.provider_id, display_name: model.provider_id, website: ""};
  const providerOnlyOlder = modelSet === "current"
    && filters.providerId !== "all"
    && catalog.models.some((model) => model.provider_id === filters.providerId)
    && catalog.models.filter((model) => model.provider_id === filters.providerId).every(isArchived);

  function leaderboardEntries(): LeaderboardEntry[] {
    if (view === "specs") return [];
    const includedIds = new Set(models.included.map((model) => model.id));
    const olderIds = new Set(models.included.filter(isArchived).map((model) => model.id));
    const archivedWithResults = new Set(benchmarksWithResults(
      catalog!.benchmarks.filter(isArchived),
      catalog!.scores.map((score) => ({modelId: score.model_id, benchmarkId: score.benchmark_id})),
      olderIds,
      view,
    ).map((benchmark) => benchmark.id));
    return catalog!.benchmarks
      .filter((benchmark) => benchmark.track === view && (!isArchived(benchmark) || archivedWithResults.has(benchmark.id)))
      .map((benchmark) => {
        const scored = catalog!.scores
          .filter((score) => score.benchmark_id === benchmark.id && includedIds.has(score.model_id))
          .map((score) => ({score, model: models.included.find((model) => model.id === score.model_id)!}));
        const rows = rankRows(scored, ({score}) => score.value, ({model}) => model.display_name, benchmark.direction)
          .map(({item: {score, model}, rank}) => {
            const provider = providerOf(model);
            return {
              key: model.id,
              rank,
              name: model.display_name,
              price: blendedPrice(model),
              label: (
                <button
                  type="button"
                  className="model-benchmark-model-button"
                  title={model.display_name}
                  aria-label={`View details for ${model.display_name}`}
                  onClick={() => setDetailSelection({kind: "model", model, provider})}
                >
                  {model.display_name}
                </button>
              ),
              badges: (
                <>
                  <TierBadge tier={model.tier} />
                  {isArchived(model) && <span className="leaderboard-older-marker">Older · {releaseYear(model)}</span>}
                </>
              ),
              value: score.value,
              unit: benchmark.unit,
              barPercent: barPercent(score.value, benchmark),
              scoreAriaLabel: `View ${benchmark.display_name} score for ${model.display_name}`,
              onSelectScore: () => setDetailSelection({kind: "score", model, provider, benchmark, score}),
            };
          });
        return {benchmark, rows};
      })
      // A card with nothing to rank is noise once a filter or a year narrows the list.
      .filter((entry) => entry.rows.length > 0);
  }

  const entries = leaderboardEntries();
  const yearOptions = models.olderGroups.map((group) => ({year: group.year, count: group.models.length}));
  if (modelSet !== "current" && modelSet !== "all" && !yearOptions.some((option) => option.year === modelSet)) {
    yearOptions.push({year: modelSet, count: 0});
  }

  return (
    <section className="model-benchmark-catalog" aria-label="Public benchmarks">
      <div className="model-benchmark-controls">
        <div className="model-benchmark-view-tabs" role="group" aria-label="Benchmark view">
          {views.map((item) => (
            <button
              key={item.id}
              type="button"
              aria-pressed={view === item.id}
              onClick={() => setView(item.id)}
            >
              {item.label}
            </button>
          ))}
        </div>
        <div className="model-benchmark-catalog-meta">
          <span>Catalog version: {catalog.catalog_version}</span>
          <span>Last verified: {catalog.last_verified_at}</span>
          {isReviewNeeded(catalog.last_verified_at) && <span className="benchmark-review-needed">Review needed</span>}
        </div>
        <div className="model-benchmark-filters">
          <label>
            Models
            <select value={modelSet} onChange={(event) => setModelSet(event.target.value)}>
              <option value="current">Current ({models.current.length})</option>
              <option value="all">Current + older ({models.current.length + models.older.length})</option>
              <optgroup label="Older, by release year">
                {yearOptions.map((option) => (
                  <option key={option.year} value={option.year}>{option.year} ({option.count})</option>
                ))}
              </optgroup>
            </select>
          </label>
          <label>
            Tier
            <select
              value={filters.tier}
              onChange={(event) => setFilters((current) => ({...current, tier: event.target.value as ModelTier | "all"}))}
            >
              <option value="all">All tiers</option>
              {(Object.keys(TIERS) as ModelTier[]).map((tier) => <option key={tier} value={tier}>{TIERS[tier].name}</option>)}
            </select>
          </label>
          <label>
            Provider
            <select
              value={filters.providerId}
              onChange={(event) => setFilters((current) => ({...current, providerId: event.target.value}))}
            >
              <option value="all">All providers</option>
              {catalog.providers.map((provider) => <option key={provider.id} value={provider.id}>{provider.display_name}</option>)}
            </select>
          </label>
          <label>
            Search full model name
            <input
              type="search"
              value={filters.query}
              onChange={(event) => setFilters((current) => ({...current, query: event.target.value}))}
            />
          </label>
        </div>
      </div>

      {providerOnlyOlder && (
        <p className="model-benchmark-older-hint">
          This provider has only older models.
          <button type="button" onClick={() => setModelSet("all")}>Show older models</button>
        </p>
      )}
      {models.included.length === 0 ? (
        providerOnlyOlder ? null : <p className="model-benchmark-tier-empty" role="status">No models match these filters</p>
      ) : view === "specs" ? (
        <ModelSpecsTable
          current={[...models.shownCurrent].sort((left, right) => left.display_name.localeCompare(right.display_name))}
          older={groupByReleaseYear(models.included.filter(isArchived))}
          providers={catalog.providers}
          onSelectModel={setDetailSelection}
        />
      ) : entries.length === 0 ? (
        <p className="model-benchmark-tier-empty" role="status">No scores match these filters</p>
      ) : (
        <BenchmarkLeaderboard
          key={view + JSON.stringify(filters) + modelSet}
          entries={entries}
          onOpenInfo={setInfoBenchmark}
        />
      )}
      <ModelBenchmarkDetails selection={detailSelection} onClose={() => setDetailSelection(null)} />
      <BenchmarkInfoModal benchmark={infoBenchmark} onClose={() => setInfoBenchmark(null)} />
    </section>
  );
}
