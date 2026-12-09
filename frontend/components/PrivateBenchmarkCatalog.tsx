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
  publicScoreFor,
  rankRows,
  scoreDelta,
  type BenchmarkDefinition,
  type BenchmarkScore,
  type BenchmarkView,
  type ModelBenchmarkCatalogPayload,
  type ModelRecord,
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
  const [providerId, setProviderId] = useState("all");
  const [query, setQuery] = useState("");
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

  const models = useMemo(
    () => (data ? filterModels(data.pub.models, {tier: "all", providerId, query}) : []),
    [data, providerId, query],
  );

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
  const hasTrackResults = priv.results.some((r) => pub.benchmarks.some((b) => b.id === r.benchmark_id && b.track === view));

  const entries: LeaderboardEntry[] = pub.benchmarks
    .filter((benchmark) => benchmark.track === view && priv.results.some((r) => r.benchmark_id === benchmark.id))
    .map((benchmark) => {
      const candidates = models.flatMap((model) => priv.configurations
        .filter((configuration) => configuration.model_id === model.id)
        .flatMap((configuration) => {
          const result = priv.results.find((r) => r.configuration_id === configuration.id && r.benchmark_id === benchmark.id);
          return result ? [{configuration, model, result, text: `${model.display_name} · ${configuration.label}`}] : [];
        }));
      const rows = rankRows(candidates, ({result}) => result.value, ({text}) => text, benchmark.direction)
        .map(({item: {configuration, model, result, text}, rank}) => {
          const publicScore = publicScoreFor(pub.scores, model.id, benchmark.id);
          const delta = publicScore ? scoreDelta(result.value, publicScore.value, benchmark.direction) : null;
          const precision = publicScore ? deltaPrecision(result.value, publicScore.value) : 1;
          const neutral = !delta || delta.favorable === null || Number(delta.delta.toFixed(precision)) === 0;
          return {
            key: configuration.id,
            rank,
            name: text,
            label: <span title={text}>{text}</span>,
            badges: <span className="leaderboard-muted">{configuration.precision}</span>,
            value: result.value,
            unit: benchmark.unit,
            barPercent: barPercent(result.value, benchmark),
            scoreAriaLabel: `View ${benchmark.display_name} result for ${model.display_name} ${configuration.label}`,
            onSelectScore: () => setSelection({configuration, model, benchmark, result, publicScore}),
            extra: publicScore && delta ? (
              <span className={`private-benchmark-delta${neutral ? "" : delta.favorable ? " favorable" : " unfavorable"}`}>
                Public {publicScore.value} ({formatDelta(delta.delta, precision)})
              </span>
            ) : <span className="private-benchmark-delta">Public —</span>,
          };
        });
      return {benchmark, rows};
    });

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
        <div className="model-benchmark-filters">
          <label>
            Provider
            <select value={providerId} onChange={(event) => setProviderId(event.target.value)}>
              <option value="all">All providers</option>
              {pub.providers.map((provider) => <option key={provider.id} value={provider.id}>{provider.display_name}</option>)}
            </select>
          </label>
          <label>
            Search full model name
            <input type="search" value={query} onChange={(event) => setQuery(event.target.value)} />
          </label>
        </div>
      </div>

      {!hasTrackResults ? (
        <p className="model-benchmark-tier-empty" role="status">
          No private results yet.
        </p>
      ) : models.length === 0 || entries.every((entry) => entry.rows.length === 0) ? (
        <p className="model-benchmark-tier-empty" role="status">No models match these filters</p>
      ) : (
        <BenchmarkLeaderboard
          key={view + providerId + query}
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

const setupRows = (setup: SetupDetail[]): Array<[string, ReactNode]> => setup.map(({label, value}) => [label, value]);
