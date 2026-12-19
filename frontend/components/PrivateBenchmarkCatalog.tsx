"use client";

import {useCallback, useEffect, useMemo, useRef, useState} from "react";
import type {ReactNode} from "react";

import {BenchmarkLeaderboard, type LeaderboardEntry} from "@/components/BenchmarkLeaderboard";
import {BenchmarkInfoModal} from "@/components/BenchmarkInfoModal";
import {DetailList, DetailSection, DetailsDialog, useDetailsFocus} from "@/components/ModelBenchmarkDetails";
import {api} from "@/lib/api";
import {
  barPercent,
  filterModels,
  NOT_RANKED_LABEL,
  publicScoreFor,
  rankRows,
  scoreDelta,
  selectModelSet,
  TIERS,
  type BenchmarkDefinition,
  type BenchmarkScore,
  type BenchmarkView,
  type ModelBenchmarkCatalogPayload,
  type ModelFilters,
  type ModelRecord,
  type ModelTier,
  type PrivateBenchmarkCatalogPayload,
  type PrivateBenchmarkResult,
  type RunConfiguration,
  type SetupDetail,
} from "@/lib/model-benchmarks";

type PrivateView = Exclude<BenchmarkView, "specs">;
const views: Array<{id: PrivateView; label: string}> = [
  {id: "text_code", label: "Text & Code"},
  {id: "multimodal", label: "Multimodal"},
];

type Selection = {
  configuration: RunConfiguration;
  model: ModelRecord;
  benchmark: BenchmarkDefinition;
  result: PrivateBenchmarkResult;
  publicScore: BenchmarkScore | undefined;
};

type Data = {pub: ModelBenchmarkCatalogPayload; priv: PrivateBenchmarkCatalogPayload};

const decimals = (n: number) => Math.max(1, String(n).split(".")[1]?.length ?? 0);
const deltaPrecision = (a: number, b: number) => Math.max(decimals(a), decimals(b));

function formatDelta(delta: number, precision: number): string {
  const text = Math.abs(delta).toFixed(precision);
  return `${delta < 0 ? "−" : "+"}${text}`;
}

export function PrivateBenchmarkCatalog(): ReactNode {
  const [data, setData] = useState<Data | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [view, setView] = useState<PrivateView>("text_code");
  const [filters, setFilters] = useState<ModelFilters>({tier: "all", providerId: "all", query: ""});
  const [modelSet, setModelSet] = useState("current");
  const [infoBenchmark, setInfoBenchmark] = useState<BenchmarkDefinition | null>(null);
  const [selection, setSelection] = useState<Selection | null>(null);
  const mountedRef = useRef(true);
  const initialLoadRef = useRef(false);

  const load = useCallback(async () => {
    if (mountedRef.current) {
      setLoading(true);
      setError("");
    }
    try {
      const [pub, priv] = await Promise.all([
        api<ModelBenchmarkCatalogPayload>("/api/model-benchmarks"),
        api<PrivateBenchmarkCatalogPayload>("/api/model-benchmarks/private"),
      ]);
      if (mountedRef.current) setData({pub, priv});
    } catch (reason) {
      if (mountedRef.current) setError(reason instanceof Error ? reason.message : "Could not load private benchmarks");
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    mountedRef.current = true;
    if (!initialLoadRef.current) {
      initialLoadRef.current = true;
      void load();
    }
    return () => {
      mountedRef.current = false;
    };
  }, [load]);

  // Only models with private results count; search matches the row text, model name and configuration label.
  const query = filters.query.trim().toLowerCase();
  const models = useMemo(() => {
    if (!data) return selectModelSet([], modelSet);
    const tested = data.pub.models.filter((model) => data.priv.configurations.some((configuration) => configuration.model_id === model.id
      && data.priv.results.some((result) => result.configuration_id === configuration.id)
      && rowText(model, configuration).toLowerCase().includes(query)));
    return selectModelSet(filterModels(tested, {...filters, query: ""}), modelSet);
  }, [data, filters, query, modelSet]);

  if (loading) return <p className="notice">Loading private benchmarks…</p>;
  if (error) {
    return (
      <section className="notice error" aria-live="polite">
        <p>{error}</p>
        <button type="button" onClick={() => void load()}>Retry</button>
      </section>
    );
  }
  if (!data) return null;

  const {pub, priv} = data;
  const testedProviders = new Set(pub.models
    .filter((model) => priv.configurations.some((configuration) => configuration.model_id === model.id))
    .map((model) => model.provider_id));
  const hasTrackResults = priv.results.some((r) => pub.benchmarks.some((b) => b.id === r.benchmark_id && b.track === view));

  const entries: LeaderboardEntry[] = pub.benchmarks
    .filter((benchmark) => benchmark.track === view && priv.results.some((r) => r.benchmark_id === benchmark.id))
    .map((benchmark) => {
      const candidates = models.included.flatMap((model) => priv.configurations
        .filter((configuration) => configuration.model_id === model.id)
        .flatMap((configuration) => {
          const result = priv.results.find((r) => r.configuration_id === configuration.id && r.benchmark_id === benchmark.id);
          const text = rowText(model, configuration);
          return result && text.toLowerCase().includes(query) ? [{configuration, model, result, text}] : [];
        }));
      // A "Not ranked" result is not comparable with the others: it is listed after them, without a rank.
      const ranked = rankRows(candidates.filter(({result}) => !notRankedReason(result)), ({result}) => result.value, ({text}) => text, benchmark.direction);
      const unranked = candidates.filter(({result}) => notRankedReason(result))
        .sort((a, b) => a.text.localeCompare(b.text))
        .map((item) => ({item, rank: null}));
      const rows = [...ranked, ...unranked]
        .map(({item: {configuration, model, result, text}, rank}) => {
          const publicScore = publicScoreFor(pub.scores, model.id, benchmark.id);
          const delta = publicScore ? scoreDelta(result.value, publicScore.value, benchmark.direction) : null;
          const precision = publicScore ? deltaPrecision(result.value, publicScore.value) : 1;
          const neutral = !delta || delta.favorable === null || Number(delta.delta.toFixed(precision)) === 0;
          const reason = notRankedReason(result);
          return {
            key: configuration.id,
            rank,
            name: text,
            label: <span>{text}</span>,
            value: result.value,
            unit: benchmark.unit,
            barPercent: barPercent(result.value, benchmark),
            scoreAriaLabel: `View ${benchmark.display_name} result for ${model.display_name} ${configuration.label}`,
            onSelectScore: () => setSelection({configuration, model, benchmark, result, publicScore}),
            extra: (
              <>
                {publicScore && delta ? (
                  <span className={`private-benchmark-delta${neutral ? "" : delta.favorable ? " favorable" : " unfavorable"}`}>
                    Public {publicScore.value} ({formatDelta(delta.delta, precision)})
                  </span>
                ) : <span className="private-benchmark-delta">Public —</span>}
                {reason && <span className="private-benchmark-delta">{NOT_RANKED_LABEL}: {reason}</span>}
              </>
            ),
          };
        });
      return {benchmark, rows};
    });

  const yearOptions = models.olderGroups.map((group) => ({year: group.year, count: group.models.length}));

  return (
    <section className="model-benchmark-catalog" aria-label="Private benchmarks">
      <div className="model-benchmark-controls">
        <div className="model-benchmark-view-tabs" role="group" aria-label="Benchmark view">
          {views.map((item) => (
            <button key={item.id} type="button" aria-pressed={view === item.id} onClick={() => setView(item.id)}>
              {item.label}
            </button>
          ))}
        </div>
        <div className="model-benchmark-catalog-meta">
          <span>Last updated: {priv.last_updated_at}</span>
        </div>
        <div className="model-benchmark-filters">
          <label>
            Models
            <select value={models.selection} onChange={(event) => setModelSet(event.target.value)}>
              <option value="current">Current ({models.current.length})</option>
              <option value="all">Current + older ({models.current.length + models.older.length})</option>
              <optgroup label="Current + older from">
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
              {pub.providers.filter((provider) => testedProviders.has(provider.id)).map((provider) => <option key={provider.id} value={provider.id}>{provider.display_name}</option>)}
            </select>
          </label>
          <label>
            Search model or configuration
            <input
              type="search"
              value={filters.query}
              onChange={(event) => setFilters((current) => ({...current, query: event.target.value}))}
            />
          </label>
        </div>
      </div>

      {!hasTrackResults ? (
        <p className="model-benchmark-tier-empty" role="status">
          No private results yet.
        </p>
      ) : entries.every((entry) => entry.rows.length === 0) ? (
        <p className="model-benchmark-tier-empty" role="status">No private results for these filters</p>
      ) : (
        <BenchmarkLeaderboard
          key={view + JSON.stringify(filters) + modelSet}
          entries={entries}
          onOpenInfo={setInfoBenchmark}
        />
      )}
      <PrivateDetails selection={selection} onClose={() => setSelection(null)} />
      <BenchmarkInfoModal benchmark={infoBenchmark} onClose={() => setInfoBenchmark(null)} />
    </section>
  );
}

function PrivateDetails({selection, onClose}: {selection: Selection | null; onClose: () => void}): ReactNode {
  const key = selection ? `${selection.configuration.id}:${selection.benchmark.id}` : null;
  const {headingRef, closeDetails} = useDetailsFocus(key, onClose);
  if (!selection) return null;
  const {configuration, model, benchmark, result, publicScore} = selection;
  return (
    <DetailsDialog labelledBy="private-details-title" onClose={closeDetails}>
      <header className="model-benchmark-details-header">
        <h2 id="private-details-title" ref={headingRef} tabIndex={-1}>Benchmark details</h2>
        <button type="button" className="benchmark-details-close" onClick={closeDetails} aria-label="Close benchmark details">Close</button>
      </header>
      <div className="benchmark-detail-sections">
        <DetailSection heading="Configuration">
          <DetailList rows={[
            ["Model", model.display_name],
            ["Label", configuration.label],
            ["Precision", configuration.precision],
            ["Engine", configuration.engine],
            ["Harness", configuration.harness],
            ...setupRows(configuration.setup),
            ...(configuration.notes ? [["Notes", configuration.notes] as [string, ReactNode]] : []),
          ]} />
        </DetailSection>
        <DetailSection heading="Private result">
          <DetailList rows={[
            ["Benchmark", benchmark.display_name],
            ["Score", `${result.value} ${benchmark.unit}`],
            ["Run at", result.run_at],
            ...setupRows(result.setup),
            ...(result.notes ? [["Notes", result.notes] as [string, ReactNode]] : []),
            ...(result.artifact_url ? [["Artifact", <a href={result.artifact_url} target="_blank" rel="noreferrer noopener">Run artifact</a>] as [string, ReactNode]] : []),
          ]} />
        </DetailSection>
        {publicScore && (
          <DetailSection heading="Public score">
            <DetailList rows={[
              ["Setup variant", benchmark.setup_variant],
              ["Score", `${publicScore.value} ${benchmark.unit}`],
              ...setupRows(publicScore.setup),
              ["Source", <a href={publicScore.source.url} target="_blank" rel="noreferrer noopener">{publicScore.source.title}</a>],
              ["Publisher", publicScore.source.publisher],
            ]} />
          </DetailSection>
        )}
      </div>
    </DetailsDialog>
  );
}

const notRankedReason = (result: PrivateBenchmarkResult) => result.setup.find((detail) => detail.label === NOT_RANKED_LABEL)?.value;

const rowText = (model: ModelRecord, configuration: RunConfiguration) => `${model.display_name} · ${configuration.label}`;

const setupRows = (setup: SetupDetail[]): Array<[string, ReactNode]> => setup.map(({label, value}) => [label, value]);
