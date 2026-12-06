"use client";

import {useCallback, useEffect, useMemo, useRef, useState} from "react";
import type {ReactNode} from "react";

import {BenchmarkInfoButton, BenchmarkInfoModal} from "@/components/BenchmarkInfoModal";
import {DetailList, DetailSection, useDetailsFocus} from "@/components/ModelBenchmarkDetails";
import {api} from "@/lib/api";
import {
  benchmarksWithResults,
  filterModels,
  isArchived,
  publicScoreFor,
  scoreDelta,
  sortByReleaseDateDesc,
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

  const cards = useMemo(() => {
    if (!data) return {current: [], older: []};
    const {pub, priv} = data;
    const benchmarkIds = new Set(pub.benchmarks.filter((b) => b.track === view).map((b) => b.id));
    const withTrackResult = new Set(priv.results.filter((r) => benchmarkIds.has(r.benchmark_id)).map((r) => r.configuration_id));
    const models = filterModels(pub.models, {tier: "all", providerId, query});
    const rowsFor = (list: ModelRecord[]) => list.flatMap((model) => priv.configurations
      .filter((c) => c.model_id === model.id && withTrackResult.has(c.id))
      .sort((a, b) => a.label.localeCompare(b.label))
      .map((configuration) => ({configuration, model})));
    const byName = [...models.filter((m) => !isArchived(m))].sort((a, b) => a.display_name.localeCompare(b.display_name));
    return {
      current: rowsFor(byName),
      older: rowsFor(sortByReleaseDateDesc(models.filter(isArchived))),
    };
  }, [data, view, providerId, query]);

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
  const providerById = new Map(pub.providers.map((p) => [p.id, p]));
  const hasTrackResults = priv.results.some((r) => pub.benchmarks.some((b) => b.id === r.benchmark_id && b.track === view));

  const renderCard = (title: string, rows: typeof cards.current) => {
    if (rows.length === 0) return null;
    const columns = benchmarksWithResults(
      pub.benchmarks,
      priv.results.flatMap((r) => {
        const configuration = rows.find((row) => row.configuration.id === r.configuration_id)?.configuration;
        return configuration ? [{modelId: configuration.model_id, benchmarkId: r.benchmark_id}] : [];
      }),
      new Set(rows.map((row) => row.model.id)),
      view,
    );
    return (
      <section className="model-benchmark-tier-section" aria-label={title}>
        <h2>{title}</h2>
        <div className="model-benchmark-matrix">
          <table>
            <thead>
              <tr>
                <th scope="col">Configuration</th>
                {columns.map((benchmark) => (
                  <th key={benchmark.id} scope="col">
                    <span>{benchmark.display_name}</span>
                    {isArchived(benchmark) && <span className="benchmark-archived-marker">Archived</span>}
                    <BenchmarkInfoButton benchmark={benchmark} onOpen={setInfoBenchmark} />
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map(({configuration, model}) => (
                <tr key={configuration.id}>
                  <th scope="row">
                    <strong>{model.display_name}</strong>
                    <span>{providerById.get(model.provider_id)?.display_name ?? "Not reported"}</span>
                    <span>{configuration.label}</span>
                    <span>{configuration.precision}</span>
                  </th>
                  {columns.map((benchmark) => {
                    const result = priv.results.find((r) => r.configuration_id === configuration.id && r.benchmark_id === benchmark.id);
                    if (!result) return <td key={benchmark.id}>Not run</td>;
                    const publicScore = publicScoreFor(pub.scores, model.id, benchmark.id);
                    const delta = publicScore ? scoreDelta(result.value, publicScore.value, benchmark.direction) : null;
                    const precision = publicScore ? deltaPrecision(result.value, publicScore.value) : 1;
                    const neutral = !delta || delta.favorable === null || Number(delta.delta.toFixed(precision)) === 0;
                    return (
                      <td key={benchmark.id}>
                        <button
                          type="button"
                          className="model-benchmark-score-button"
                          aria-label={`View ${benchmark.display_name} result for ${model.display_name} ${configuration.label}`}
                          onClick={() => setSelection({configuration, model, benchmark, result, publicScore})}
                        >
                          {result.value} {benchmark.unit}
                        </button>
                        {publicScore && delta ? (
                          <span className={`private-benchmark-delta${neutral ? "" : delta.favorable ? " favorable" : " unfavorable"}`}>
                            Public {publicScore.value} ({formatDelta(delta.delta, precision)})
                          </span>
                        ) : <span className="private-benchmark-delta">Public —</span>}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    );
  };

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

      {hasTrackResults ? (
        <div className="model-benchmark-tier-sections">
          {renderCard("Current models", cards.current)}
          {renderCard("Older models", cards.older)}
        </div>
      ) : (
        <p className="model-benchmark-tier-empty" role="status">
          No private results yet. Add them in <code>backend/app/model_benchmarks/private_catalog.py</code>.
        </p>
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
    <aside className="model-benchmark-details" aria-labelledby="private-details-title" tabIndex={-1}>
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
    </aside>
  );
}

const setupRows = (setup: SetupDetail[]): Array<[string, ReactNode]> => setup.map(({label, value}) => [label, value]);
