"use client";

import {useEffect, useMemo, useState, type ReactNode} from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import {api, download} from "@/lib/api";
import {AuthImage} from "@/components/AuthImage";
import {MetricInfoButton, MetricInfoModal} from "@/components/MetricInfoModal";
import {
  RUN_MODE_LABELS,
  type Metric,
  type MetricInfo,
  type Run,
  type RunResultDetail,
  type RunResultPage,
  type Summary,
} from "@/lib/types";

const PAGE_SIZE = 100;

export function metricLabel(metricsByKey: Map<string, Metric>, key: string): string {
  return metricsByKey.get(key)?.display_name ?? key;
}

// One format for pass rates everywhere (app, HTML report): one decimal.
export function passRateText(
  summary: Summary,
  direction?: MetricInfo["score_direction"],
): string {
  if (summary.pass_rate === null) {
    return summary.threshold === null ? "No threshold" : "No pass rate: nothing scored";
  }
  const rate = `${(summary.pass_rate * 100).toFixed(1)}% pass`;
  if (summary.threshold === null) return rate;
  const sign = direction === "lower_is_better" ? "≤ " : direction === "higher_is_better" ? "≥ " : "";
  return `${rate} · passes at ${sign}${summary.threshold}`;
}

type ResultContentBlock =
  | {type: "text"; text: string}
  | {type: "image"; asset_id: string};

function isResultContentBlock(block: unknown): block is ResultContentBlock {
  if (!block || typeof block !== "object" || Array.isArray(block)) return false;
  const value = block as Record<string, unknown>;
  return (
    (value.type === "text" && typeof value.text === "string") ||
    (value.type === "image" && typeof value.asset_id === "string")
  );
}

function ContentBlocks({
  blocks,
  label,
  workspaceId,
}: {
  blocks: unknown;
  label: string;
  workspaceId: string;
}) {
  if (!Array.isArray(blocks)) return null;
  let images = 0;
  return blocks.filter(isResultContentBlock).map((block, index) =>
    block.type === "text" ? (
      <p key={`text-${index}`}>{block.text}</p>
    ) : (
      <AuthImage
        key={`image-${index}`}
        path={`/api/workspaces/${workspaceId}/assets/${block.asset_id}`}
        alt={`${label} image ${(images += 1)}`}
      />
    ),
  );
}

function LazyDetails({
  children,
  className,
  summary,
}: {
  children: ReactNode;
  className?: string;
  summary: string;
}) {
  const [open, setOpen] = useState(false);
  return (
    <details className={className} open={open}>
      <summary
        onClick={(event) => {
          event.preventDefault();
          setOpen((current) => !current);
        }}
      >
        {summary}
      </summary>
      {open && children}
    </details>
  );
}

function filteredOtherDetails(
  details: Record<string, unknown>,
  fields: Record<string, unknown>,
  typedFields: string[],
  extraSample: Record<string, unknown> = {},
) {
  const otherDetails = {...details};
  const otherSample = {...fields};
  typedFields.forEach((key) => delete otherSample[key]);
  Object.assign(otherSample, extraSample);
  for (const key of ["metadata", "tags", "source", "expected_outcome"]) {
    if (!otherSample[key]) delete otherSample[key];
    else if (Array.isArray(otherSample[key]) && !otherSample[key].length) delete otherSample[key];
    else if (
      typeof otherSample[key] === "object" &&
      !Array.isArray(otherSample[key]) &&
      !Object.keys(otherSample[key] as object).length
    ) delete otherSample[key];
  }
  const source = otherSample.source;
  if (
    source &&
    typeof source === "object" &&
    !Array.isArray(source) &&
    !(source as Record<string, unknown>).event_id &&
    !(source as Record<string, unknown>).external_id
  ) delete otherSample.source;
  if (Object.keys(otherSample).length) otherDetails.sample = otherSample;
  else delete otherDetails.sample;
  return Object.keys(otherDetails).length ? otherDetails : null;
}

function resultDetailView(details: Record<string, unknown> | null) {
  const sample = details?.sample;
  if (!sample || typeof sample !== "object" || Array.isArray(sample)) {
    return {
      trustedContext: null,
      agentTrace: null,
      toolsCalled: null,
      expectedTools: null,
      turns: null,
      chatbotRole: null,
      conversationContext: null,
      mcpEvents: null,
      inputBlocks: null,
      outputBlocks: null,
      otherDetails: details && Object.keys(details).length ? details : null,
    };
  }

  const fields = sample as Record<string, unknown>;
  const trustedContext = fields.context ?? null;
  if (fields.kind === "multimodal") {
    return {
      trustedContext: null,
      agentTrace: null,
      toolsCalled: null,
      expectedTools: null,
      turns: null,
      chatbotRole: null,
      conversationContext: null,
      mcpEvents: null,
      inputBlocks: fields.input ?? null,
      outputBlocks: fields.actual_output ?? null,
      otherDetails: filteredOtherDetails(details, fields, [
        "kind",
        "input",
        "actual_output",
        "normalizer_revision",
      ]),
    };
  }
  if (fields.kind === "conversation") {
    const mcpMetadata = fields.mcp_metadata;
    const keepMcpMetadata =
      mcpMetadata &&
      typeof mcpMetadata === "object" &&
      !Array.isArray(mcpMetadata) &&
      Array.isArray((mcpMetadata as Record<string, unknown>).servers) &&
      ((mcpMetadata as Record<string, unknown>).servers as unknown[]).length > 0;
    return {
      trustedContext: null,
      agentTrace: null,
      toolsCalled: null,
      expectedTools:
        Array.isArray(fields.expected_tools) && fields.expected_tools.length
          ? fields.expected_tools
          : null,
      turns: fields.turns ?? null,
      chatbotRole: fields.chatbot_role ?? null,
      conversationContext:
        Array.isArray(fields.conversation_context) && !fields.conversation_context.length
          ? null
          : fields.conversation_context ?? null,
      mcpEvents:
        Array.isArray(fields.mcp_events) && !fields.mcp_events.length
          ? null
          : fields.mcp_events ?? null,
      inputBlocks: null,
      outputBlocks: null,
      otherDetails: filteredOtherDetails(
        details,
        fields,
        [
          "kind",
          "turns",
          "chatbot_role",
          "conversation_context",
          "expected_tools",
          "mcp_metadata",
          "mcp_events",
          "normalizer_revision",
        ],
        keepMcpMetadata ? {mcp_metadata: mcpMetadata} : {},
      ),
    };
  }
  if (fields.kind !== "agent_trace") {
    return {
      trustedContext,
      agentTrace: null,
      toolsCalled: null,
      expectedTools: null,
      turns: null,
      chatbotRole: null,
      conversationContext: null,
      mcpEvents: null,
      inputBlocks: null,
      outputBlocks: null,
      otherDetails: details,
    };
  }

  return {
    trustedContext,
    agentTrace: fields.agent_trace ?? null,
    toolsCalled: fields.tools_called ?? null,
    expectedTools: fields.expected_tools ?? null,
    turns: null,
    chatbotRole: null,
    conversationContext: null,
    mcpEvents: null,
    inputBlocks: null,
    outputBlocks: null,
    otherDetails: filteredOtherDetails(details, fields, [
      "kind",
      "context",
      "agent_trace",
      "tools_called",
      "expected_tools",
      "normalizer_revision",
    ]),
  };
}

// Loads one row's heavy details (trace, conversation) when its drill-down opens.
// `version` changes as the run progresses, so an open drill-down picks up new scores.
function ResultMetadata({path, version, workspaceId}: {path: string; version: string; workspaceId: string}) {
  const [detail, setDetail] = useState<RunResultDetail | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let cancelled = false;
    api<RunResultDetail>(path)
      .then((next) => {
        if (cancelled) return;
        setDetail(next);
        setError("");
      })
      .catch((reason) => {
        if (!cancelled) setError(reason instanceof Error ? reason.message : "Could not load details");
      });
    return () => {
      cancelled = true;
    };
  }, [path, version]);
  if (error) return <p className="error">{error}</p>;
  if (!detail) return <p className="muted">Loading details…</p>;
  const detailView = resultDetailView(detail.details);
  return (
    <div className="result-metadata-body">
      {detailView.trustedContext !== null && (
        <div>
          <strong>Trusted context</strong>
          <pre>{JSON.stringify(detailView.trustedContext, null, 2)}</pre>
        </div>
      )}
      {detailView.inputBlocks !== null && (
        <div>
          <strong>Input blocks</strong>
          <ContentBlocks
            blocks={detailView.inputBlocks}
            label="Input"
            workspaceId={workspaceId}
          />
        </div>
      )}
      {detailView.outputBlocks !== null && (
        <div>
          <strong>Output blocks</strong>
          <ContentBlocks
            blocks={detailView.outputBlocks}
            label="Output"
            workspaceId={workspaceId}
          />
        </div>
      )}
      {detailView.agentTrace !== null && (
        <div>
          <strong>Agent trace</strong>
          <pre>{JSON.stringify(detailView.agentTrace, null, 2)}</pre>
        </div>
      )}
      {detailView.toolsCalled !== null && (
        <div>
          <strong>Tools called</strong>
          <pre>{JSON.stringify(detailView.toolsCalled, null, 2)}</pre>
        </div>
      )}
      {detailView.expectedTools !== null && (
        <div>
          <strong>Expected tools</strong>
          <pre>{JSON.stringify(detailView.expectedTools, null, 2)}</pre>
        </div>
      )}
      {detailView.turns !== null && (
        <div>
          <strong>Turns</strong>
          <pre>{JSON.stringify(detailView.turns, null, 2)}</pre>
        </div>
      )}
      {detailView.chatbotRole !== null && (
        <div>
          <strong>Chatbot role</strong>
          <p>{String(detailView.chatbotRole)}</p>
        </div>
      )}
      {detailView.conversationContext !== null && (
        <div>
          <strong>Conversation context</strong>
          <pre>
            {JSON.stringify(detailView.conversationContext, null, 2)}
          </pre>
        </div>
      )}
      {detailView.mcpEvents !== null && (
        <div>
          <strong>MCP events</strong>
          <pre>{JSON.stringify(detailView.mcpEvents, null, 2)}</pre>
        </div>
      )}
      {detailView.otherDetails !== null && (
        <div>
          <strong>Details</strong>
          <pre>{JSON.stringify(detailView.otherDetails, null, 2)}</pre>
        </div>
      )}
      {detail.usage !== null && (
        <div>
          <strong>Usage</strong>
          <pre>{JSON.stringify(detail.usage, null, 2)}</pre>
        </div>
      )}
      {detail.estimated_cost !== null && (
        <div>
          <strong>Estimated cost</strong>
          <p>${detail.estimated_cost.toFixed(6)}</p>
        </div>
      )}
    </div>
  );
}

export function RunReport({
  workspaceId,
  runId,
  onDeleted,
}: {
  workspaceId: string;
  runId: string;
  onDeleted?: () => void;
}) {
  const [run, setRun] = useState<Run | null>(null);
  const [page, setPage] = useState<RunResultPage | null>(null);
  const [offset, setOffset] = useState(0);
  const [metrics, setMetrics] = useState<Metric[]>([]);
  const [activeMetric, setActiveMetric] = useState<Metric | null>(null);
  const [failuresOnly, setFailuresOnly] = useState(false);
  const [sortMetric, setSortMetric] = useState("");
  const [error, setError] = useState("");
  // Failed user actions (cancel, delete, download); polling never clears it.
  const [actionError, setActionError] = useState("");
  const base = `/api/workspaces/${workspaceId}/runs/${runId}`;
  // Rows only change when the run makes progress or changes status.
  const runVersion = run ? `${run.status}:${run.progress_done}` : "";

  // Poll the run itself (status, progress, summaries); it is small.
  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>;
    let stopped = false;
    async function load() {
      try {
        const nextRun = await api<Run>(base);
        if (stopped) return;
        setRun(nextRun);
        setError("");
        if (["pending", "running"].includes(nextRun.status)) {
          timer = setTimeout(load, 2000);
        }
      } catch (reason) {
        if (stopped) return;
        setError(reason instanceof Error ? reason.message : "Could not load run");
        // One failed refresh must not stop polling: try again a little later.
        timer = setTimeout(load, 5000);
      }
    }
    load();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, [base]);

  // Fetch one page of rows, again only when the run has moved on.
  useEffect(() => {
    if (!runVersion) return;
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout>;
    const query = new URLSearchParams({limit: String(PAGE_SIZE), offset: String(offset)});
    if (failuresOnly) query.set("failures_only", "true");
    if (sortMetric) query.set("sort", sortMetric);
    function load() {
      api<RunResultPage>(`${base}/results?${query}`)
        .then((next) => {
          if (cancelled) return;
          setPage(next);
          setError("");
        })
        .catch((reason) => {
          if (cancelled) return;
          // The old page no longer matches what was asked for: drop it and retry,
          // since a finished run never changes runVersion again.
          setPage(null);
          setError(reason instanceof Error ? reason.message : "Could not load results");
          timer = setTimeout(load, 5000);
        });
    }
    load();
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [base, runVersion, offset, failuresOnly, sortMetric]);

  async function cancelRun() {
    setActionError("");
    try {
      setRun(await api<Run>(`${base}/cancel`, {method: "POST"}));
    } catch (reason) {
      setActionError(reason instanceof Error ? reason.message : "Could not cancel the run");
      // The run may have finished meanwhile: show its real state.
      api<Run>(base).then(setRun).catch(() => undefined);
    }
  }

  async function deleteRun(name: string) {
    if (!window.confirm(`Delete run "${name}" and all its results? This cannot be undone.`)) return;
    setActionError("");
    try {
      await api(base, {method: "DELETE"});
      onDeleted?.();
    } catch (reason) {
      setActionError(reason instanceof Error ? reason.message : "Could not delete the run");
    }
  }

  function save(path: string, filename: string) {
    setActionError("");
    download(`${base}/${path}`, filename).catch((reason) => {
      setActionError(reason instanceof Error ? reason.message : "Download failed");
    });
  }

  useEffect(() => {
    let cancelled = false;
    api<Metric[]>("/api/metrics")
      .then((catalog) => {
        if (!cancelled) setMetrics(catalog);
      })
      .catch(() => undefined);
    return () => {
      cancelled = true;
    };
  }, []);

  const metricKeys = run?.metric_config.metrics.map((item) => item.key) ?? [];
  const metricsByKey = useMemo(
    () => new Map(metrics.map((metric) => [metric.key, metric])),
    [metrics],
  );
  const comparisonSummaries = useMemo(
    () =>
      (run?.summaries ?? []).flatMap((summary) => {
        const direction = metricsByKey.get(summary.metric_key)?.info.score_direction;
        const mean = summary.mean;
        if (!direction || mean === null) return [];
        return [{
          ...summary,
          raw_mean: mean,
          comparison_score: direction === "lower_is_better" ? 1 - mean : mean,
          score_direction: direction,
        }];
      }),
    [metricsByKey, run],
  );
  const comparisonTooltip = (
    _value: unknown,
    _name: unknown,
    item: {payload?: {raw_mean: number; score_direction: string}},
  ) => {
    const point = item.payload;
    if (!point) return ["", "Comparable quality"];
    const direction = point.score_direction === "lower_is_better"
      ? "Lower is better"
      : "Higher is better";
    return [`Raw ${point.raw_mean.toFixed(3)} · ${direction}`, "Comparable quality"];
  };
  const rows = page?.results ?? [];
  const histogram = useMemo(
    () =>
      ["0–.2", ".2–.4", ".4–.6", ".6–.8", ".8–1"].map((range, index) => ({
        range,
        count: page?.score_buckets[index] ?? 0,
      })),
    [page],
  );

  if (!run) {
    return error
      ? <p className="notice error">{error}</p>
      : <div className="loading">Loading evaluation…</div>;
  }
  const total = page?.total ?? 0;

  return (
    <div className="stack">
      <header className="page-header">
        <div>
          <p className="eyebrow">{RUN_MODE_LABELS[run.mode] ?? run.mode}</p>
          <h1>{run.name}</h1>
          <div className="status-line">
            <span className={`status ${run.status}`}>{run.status}</span>
            <span>{run.progress_done}/{run.progress_total} rows</span>
          </div>
        </div>
        <div className="actions">
          {["pending", "running"].includes(run.status) && (
            <button
              className="danger"
              onClick={cancelRun}
            >
              Cancel
            </button>
          )}
          <button aria-label="Download HTML report" onClick={() => save("report.html", `${run.name}.html`)}>HTML report</button>
          <button aria-label="Download CSV results" onClick={() => save("results.csv", `${run.name}.csv`)}>CSV</button>
          <button aria-label="Download JSON results" onClick={() => save("results.json", `${run.name}.json`)}>JSON</button>
          {run.status !== "running" && (
            <button className="danger" onClick={() => deleteRun(run.name)}>
              Delete
            </button>
          )}
        </div>
      </header>

      {["pending", "running"].includes(run.status) && (
        <div className="progress"><span style={{width: `${run.progress_total ? run.progress_done / run.progress_total * 100 : 2}%`}} /></div>
      )}
      {error && <p className="notice error">{error}</p>}
      {actionError && <p className="notice error">{actionError}</p>}
      {run.error && <p className="notice error">{run.error}</p>}

      <div className="summary-grid">
        {run.summaries.map((summary) => {
          const metric = metricsByKey.get(summary.metric_key);
          const direction = metric?.info.score_direction;
          return (
            <article className="summary-card" key={summary.metric_key}>
              <small>{metricLabel(metricsByKey, summary.metric_key)}</small>
              {metric && <MetricInfoButton metric={metric} onOpen={setActiveMetric} />}
              <strong>{summary.mean === null ? "—" : summary.mean.toFixed(3)}</strong>
              {summary.p50 !== null && <span>Median {summary.p50.toFixed(3)}</span>}
              <span>{passRateText(summary, direction)}</span>
              {summary.scored_count !== null && (
                <span>{summary.scored_count} scored · {summary.errored_count ?? 0} errored</span>
              )}
              <span>
                {direction === "lower_is_better"
                  ? "Lower is better"
                  : direction === "higher_is_better"
                    ? "Higher is better"
                    : "Direction unavailable"}
              </span>
            </article>
          );
        })}
      </div>

      <MetricInfoModal metric={activeMetric} onClose={() => setActiveMetric(null)} />

      <div className="chart-grid">
        <section className="panel chart-panel">
          <h2>Comparable quality</h2>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={comparisonSummaries} layout="vertical" margin={{left: 24, right: 12}}>
              <CartesianGrid strokeDasharray="3 3" horizontal={false} />
              <XAxis type="number" domain={[0, 1]} />
              <YAxis
                type="category"
                dataKey="metric_key"
                width={140}
                tickFormatter={(key: string) => metricLabel(metricsByKey, key)}
              />
              <Tooltip
                formatter={comparisonTooltip}
                labelFormatter={(key) => metricLabel(metricsByKey, String(key))}
              />
              <Bar dataKey="comparison_score" fill="var(--primary)" radius={[0, 7, 7, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </section>
        <section className="panel chart-panel">
          <h2>Metric score distribution</h2>
          <p className="muted">
            Every metric score of every row, higher is better: lower-is-better metrics count as 1 − score.
          </p>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={histogram}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="range" label={{value: "Score (higher is better)", position: "insideBottom", offset: -4}} />
              <YAxis allowDecimals={false} label={{value: "Metric scores", angle: -90, position: "insideLeft"}} />
              <Tooltip />
              <Bar dataKey="count" name="Metric scores" fill="var(--primary)" radius={[7, 7, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </section>
        {comparisonSummaries.length > 2 && (
          <section className="panel chart-panel">
            <h2>Metric profile</h2>
            <ResponsiveContainer width="100%" height={260}>
              <RadarChart data={comparisonSummaries} outerRadius="70%" margin={{top: 8, right: 64, bottom: 8, left: 64}}>
                <PolarGrid />
                <PolarAngleAxis
                  dataKey="metric_key"
                  tickFormatter={(key: string) => metricLabel(metricsByKey, key)}
                />
                <PolarRadiusAxis domain={[0, 1]} tick={false} axisLine={false} />
                <Tooltip
                  formatter={comparisonTooltip}
                  labelFormatter={(key) => metricLabel(metricsByKey, String(key))}
                />
                <Radar dataKey="comparison_score" stroke="var(--primary)" fill="var(--primary)" fillOpacity={0.3} />
              </RadarChart>
            </ResponsiveContainer>
          </section>
        )}
      </div>

      <section className="panel">
        <div className="table-controls">
          <h2>Row results <span className="muted">({total})</span></h2>
          <label className="check"><input type="checkbox" checked={failuresOnly} onChange={(event) => { setFailuresOnly(event.target.checked); setOffset(0); }} /> Failures only</label>
          <label>Sort by<select value={sortMetric} onChange={(event) => { setSortMetric(event.target.value); setOffset(0); }}><option value="">Dataset order</option>{metricKeys.map((key) => <option key={key} value={key}>{metricLabel(metricsByKey, key)}</option>)}</select></label>
        </div>
        <div className="table-wrap">
          <table>
            <thead><tr><th>#</th><th>Input / output</th>{metricKeys.map((key) => <th key={key}>{metricLabel(metricsByKey, key)}</th>)}<th>{run.mode === "endpoint" ? "Endpoint latency" : "Processing time"}</th></tr></thead>
            <tbody>
              {rows.map((row) => {
                const hasMetadata =
                  row.has_details || row.usage !== null || row.estimated_cost !== null;
                return (
                  <tr key={row.id}>
                    <td>{row.row_index + 1}</td>
                    <td className="copy-cell">
                      <strong>{row.input}</strong>
                      <p>{row.actual}</p>
                      {row.in_progress && <span className="muted">Calling endpoint…</span>}
                      {row.error && <span className="error">{row.error}</span>}
                      {row.contexts && (
                        <details>
                          <summary>Contexts</summary>
                          <pre>{JSON.stringify(row.contexts, null, 2)}</pre>
                        </details>
                      )}
                      {hasMetadata && (
                        <LazyDetails className="result-metadata" summary="Result metadata">
                          <ResultMetadata path={`${base}/results/${row.id}`} version={runVersion} workspaceId={workspaceId} />
                        </LazyDetails>
                      )}
                    </td>
                    {metricKeys.map((key) => {
                      const score = row.scores[key];
                      return (
                        <td key={key}>
                          <span
                            className={`score${score?.passed === true ? " good" : score?.passed === false ? " bad" : ""}`}
                          >
                            {score?.in_progress ? "Scoring…" : (score?.score?.toFixed(3) ?? "—")}
                          </span>
                          {(score?.reason || score?.error) && (
                            <details>
                              <summary>Details</summary>
                              <p>{score.reason ?? score.error}</p>
                            </details>
                          )}
                        </td>
                      );
                    })}
                    <td>{row.latency_ms === null ? "—" : `${row.latency_ms} ms`}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        {total > PAGE_SIZE && (
          <div className="list-row">
            <button className="ghost" disabled={offset === 0} onClick={() => setOffset(offset - PAGE_SIZE)}>
              Previous
            </button>
            <span>Rows {offset + 1}–{Math.min(offset + PAGE_SIZE, total)} of {total}</span>
            <button className="ghost" disabled={offset + PAGE_SIZE >= total} onClick={() => setOffset(offset + PAGE_SIZE)}>
              Next
            </button>
          </div>
        )}
      </section>
    </div>
  );
}
