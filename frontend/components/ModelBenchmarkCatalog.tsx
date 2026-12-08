"use client";

import {useCallback, useEffect, useMemo, useRef, useState} from "react";
import type {ReactNode} from "react";

import {BenchmarkInfoModal} from "@/components/BenchmarkInfoModal";
import {ModelBenchmarkDetails, type DetailSelection} from "@/components/ModelBenchmarkDetails";
import {BenchmarkLeaderboard, TierBadge, type LeaderboardEntry} from "@/components/BenchmarkLeaderboard";
import {ModelBenchmarkMatrix} from "@/components/ModelBenchmarkMatrix";
import {api} from "@/lib/api";
import {
  benchmarksWithResults,
  filterModels,
  groupByReleaseYear,
  isArchived,
  isReviewNeeded,
  barPercent,
  pickReleaseYear,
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
  const [olderSelection, setOlderSelection] = useState("none");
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
    if (!catalog) return {current: [], older: [], olderGroups: [], resolvedOlder: "none", included: []};

    const filtered = filterModels(catalog.models, filters);
    const current = filtered.filter((model) => !isArchived(model));
    const older = sortByReleaseDateDesc(filtered.filter(isArchived));
    const olderGroups = groupByReleaseYear(older);
    const years = olderGroups.map((group) => group.year);
    const resolvedOlder = olderSelection === "none" || years.length === 0 ? "none" : pickReleaseYear(olderSelection, years);
    const shownOlder = resolvedOlder === "none" ? [] : resolvedOlder === "all" ? older : older.filter((model) => releaseYear(model) === resolvedOlder);
    return {current, older, olderGroups, resolvedOlder, included: [...current, ...shownOlder]};
  }, [catalog, filters, olderSelection]);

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
  const providerOnlyOlder = olderSelection === "none"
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
      });
  }

  return (
    <section className="model-benchmark-catalog" aria-label="Model benchmarks">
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
        <div className="model-benchmark-filters">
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
        <div className="model-benchmark-control-group" role="group" aria-label="Tier">
          <span aria-hidden="true">Tier</span>
          {(["all", ...Object.keys(TIERS)] as Array<ModelTier | "all">).map((tier) => (
            <button
              key={tier}
              type="button"
              aria-pressed={filters.tier === tier}
              onClick={() => setFilters((current) => ({...current, tier}))}
            >
              {tier === "all" ? "All" : TIERS[tier].name}
            </button>
          ))}
        </div>
        <div className="model-benchmark-control-group" role="group" aria-label="Older models">
          <span aria-hidden="true">Older models</span>
          {[
            {id: "none", label: "None"},
            {id: "all", label: `All (${models.older.length})`},
            ...models.olderGroups.map((group) => ({id: group.year, label: `${group.year} (${group.models.length})`})),
          ].map((option) => (
            <button
              key={option.id}
              type="button"
              aria-pressed={models.resolvedOlder === option.id}
              onClick={() => setOlderSelection(option.id)}
            >
              {option.label}
            </button>
          ))}
        </div>
        <div className="model-benchmark-catalog-meta">
          <span>Catalog version: {catalog.catalog_version}</span>
          <span>Last verified: {catalog.last_verified_at}</span>
          {isReviewNeeded(catalog.last_verified_at) && <span className="benchmark-review-needed">Review needed</span>}
        </div>
      </div>

      {providerOnlyOlder && (
        <p className="model-benchmark-older-hint">
          This provider has only older models.
          <button type="button" onClick={() => setOlderSelection("all")}>Show older models</button>
        </p>
      )}
      {models.included.length === 0 ? (
        <p className="model-benchmark-tier-empty" role="status">No models match these filters</p>
      ) : view === "specs" ? (
        // Interim: Task 4 replaces this with the specs comparison view.
        <ModelBenchmarkMatrix
          view="specs"
          models={models.included}
          providers={catalog.providers}
          benchmarks={[]}
          scores={catalog.scores}
          sort={null}
          onSort={() => undefined}
          onOpenInfo={setInfoBenchmark}
          onSelectScore={setDetailSelection}
          onSelectModel={setDetailSelection}
        />
      ) : (
        <BenchmarkLeaderboard
          key={view + JSON.stringify(filters) + models.resolvedOlder}
          entries={leaderboardEntries()}
          onOpenInfo={setInfoBenchmark}
        />
      )}
      <ModelBenchmarkDetails selection={detailSelection} onClose={() => setDetailSelection(null)} />
      <BenchmarkInfoModal benchmark={infoBenchmark} onClose={() => setInfoBenchmark(null)} />
    </section>
  );
}
