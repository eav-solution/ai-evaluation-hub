"use client";

import {useEffect, useId, useRef, useState} from "react";
import type {ReactNode} from "react";

import {Bar, BarChart, CartesianGrid, LabelList, ResponsiveContainer, Scatter, ScatterChart, Tooltip, XAxis, YAxis} from "recharts";

import {BenchmarkInfoButton} from "@/components/BenchmarkInfoModal";
import {DetailsDialog} from "@/components/ModelBenchmarkDetails";
import {
  directionLabel,
  fractionDigits,
  groupBenchmarksByCategory,
  isArchived,
  paretoFrontier,
  TIERS,
  type BenchmarkDefinition,
  type ModelTier,
} from "@/lib/model-benchmarks";

export type LeaderboardRow = {
  key: string;
  /** Null for a row listed without a rank (not comparable with the others); it goes last and stays out of charts. */
  rank: number | null;
  /** Plain-text name, used as the axis label in the chart popup. */
  name: string;
  /** Comparable price in USD per 1M tokens; rows without one are left out of the price view, $0 is listed as free. */
  price?: number | null;
  label: ReactNode;
  badges?: ReactNode;
  value: number;
  unit: string;
  barPercent: number;
  scoreAriaLabel: string;
  onSelectScore: () => void;
  extra?: ReactNode;
};

export type LeaderboardEntry = {benchmark: BenchmarkDefinition; rows: LeaderboardRow[]};

const TOP_N = 5;

export function TierBadge({tier}: {tier: ModelTier}): ReactNode {
  const {letter, name} = TIERS[tier];
  return (
    <span className="leaderboard-tier-badge">
      <span aria-hidden="true">{letter}</span>
      <span className="sr-only">{name}</span>
    </span>
  );
}

/** Price against score: the frontier is every model that no other model beats on both. */
function ParetoChart({entry}: {entry: LeaderboardEntry}): ReactNode {
  const {benchmark, rows} = entry;
  const priced = rows.flatMap((row) => (row.price != null ? [{key: row.key, name: row.name, price: row.price, value: row.value}] : []));
  // The frontier counts free models; a log scale has no zero, so they are named in the caption instead of drawn.
  const onFrontier = paretoFrontier(priced, benchmark.direction);
  const points = priced.filter((point) => point.price > 0);
  const free = priced.filter((point) => point.price === 0);
  const frontier = points.filter((point) => onFrontier.has(point.key)).sort((a, b) => a.price - b.price);
  const rest = points.filter((point) => !onFrontier.has(point.key));
  const frontierNames = priced.filter((point) => onFrontier.has(point.key)).sort((a, b) => a.price - b.price).map((point) => point.name);
  const unpriced = rows.length - priced.length;
  // Log axis: pad the range a little and tick at 1-2-5 steps, which recharts does not pick on its own.
  const prices = points.map((point) => point.price);
  const domain = [Math.min(...prices) / 1.4, Math.max(...prices) * 1.4];
  const ticks = [-3, -2, -1, 0, 1, 2, 3]
    .flatMap((power) => [1, 2, 5].map((step) => Number((step * 10 ** power).toPrecision(1))))
    .filter((tick) => tick >= domain[0] && tick <= domain[1]);

  if (priced.length === 0) return <p className="leaderboard-empty">No listed model has a reported price.</p>;
  return (
    <>
      {points.length > 0 && <div className="leaderboard-chart" style={{height: 380}}>
        <ResponsiveContainer width="100%" height="100%">
          <ScatterChart margin={{top: 16, right: 110, bottom: 28, left: 0}}>
            <CartesianGrid stroke="var(--line-soft)" />
            <XAxis
              type="number"
              dataKey="price"
              scale="log"
              domain={domain}
              ticks={ticks}
              tick={{fontSize: 11}}
              tickFormatter={(price: number) => `$${price}`}
              label={{value: "Blended price, USD per 1M tokens (log scale)", position: "insideBottom", offset: -16, fontSize: 11}}
            />
            <YAxis
              type="number"
              dataKey="value"
              domain={["auto", "auto"]}
              reversed={benchmark.direction === "lower_is_better"}
              tick={{fontSize: 11}}
              width={48}
            />
            <Tooltip
              cursor={{strokeDasharray: "3 3"}}
              content={({payload}) => {
                const point = payload?.[0]?.payload as (typeof points)[number] | undefined;
                return point ? (
                  <div className="leaderboard-chart-tooltip">
                    <strong>{point.name}</strong>
                    <span>{point.value} {benchmark.unit}</span>
                    <span>${point.price.toFixed(2)} per 1M tokens</span>
                  </div>
                ) : null;
              }}
            />
            <Scatter data={rest} fill="var(--subtle)" isAnimationActive={false} />
            <Scatter data={frontier} fill="var(--primary)" line={{stroke: "var(--primary)", strokeWidth: 2}} isAnimationActive={false}>
              <LabelList dataKey="name" position="right" fontSize={11} />
            </Scatter>
          </ScatterChart>
        </ResponsiveContainer>
      </div>}
      <p className="leaderboard-chart-caption">
        <strong>Pareto frontier:</strong> {frontierNames.join(", ")}. No other listed model is both cheaper
        and better. Price is the base rate blended 3 input : 1 output.
        {free.length > 0 && ` Free ($0, not drawn on the log scale): ${free.map((point) => point.name).join(", ")}.`}
        {unpriced > 0 && ` ${unpriced} without a reported price left out.`}
      </p>
    </>
  );
}

/** Popup chart of one benchmark: every row as ranked bars, or price against score. */
function LeaderboardChart({entry, onClose}: {entry: LeaderboardEntry; onClose: () => void}): ReactNode {
  const {benchmark} = entry;
  const rows = entry.rows.filter((row) => row.rank !== null);
  const id = useId();
  const [mode, setMode] = useState<"ranking" | "price">("ranking");
  const hasPrices = rows.some((row) => row.price != null);
  return (
    <DetailsDialog labelledBy={`${id}-chart-title`} onClose={onClose}>
      <header className="model-benchmark-details-header">
        <div>
          <h2 id={`${id}-chart-title`}>{benchmark.display_name}</h2>
          <p className="leaderboard-chart-caption">{rows.length} shown · {benchmark.unit} · {directionLabel(benchmark.direction)}</p>
        </div>
        <button type="button" className="benchmark-details-close" onClick={onClose} aria-label="Close chart">Close</button>
      </header>
      {hasPrices && (
        <div className="model-benchmark-view-tabs" role="group" aria-label="Chart type">
          <button type="button" aria-pressed={mode === "ranking"} onClick={() => setMode("ranking")}>Ranking</button>
          <button type="button" aria-pressed={mode === "price"} onClick={() => setMode("price")}>Price vs score</button>
        </div>
      )}
      {mode === "price" ? <ParetoChart entry={{benchmark, rows}} /> : (
        <div className="leaderboard-chart" style={{height: rows.length * 30 + 40}}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rows} layout="vertical" margin={{top: 0, right: 48, bottom: 0, left: 0}}>
              <XAxis type="number" tick={{fontSize: 11}} />
              <YAxis type="category" dataKey="name" width={190} interval={0} tick={{fontSize: 12}} />
              <Tooltip cursor={{fill: "var(--surface-3)"}} formatter={(value) => [`${value} ${benchmark.unit}`, benchmark.display_name]} />
              <Bar dataKey="value" fill="var(--primary)" radius={[0, 4, 4, 0]} isAnimationActive={false}>
                <LabelList dataKey="value" position="right" fontSize={11} />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </DetailsDialog>
  );
}

function LeaderboardCard({entry, onOpenInfo}: {entry: LeaderboardEntry; onOpenInfo: (b: BenchmarkDefinition) => void}): ReactNode {
  const {benchmark, rows} = entry;
  const id = useId();
  const [expanded, setExpanded] = useState(false);
  const [charting, setCharting] = useState(false);
  const chartButtonRef = useRef<HTMLButtonElement>(null);
  const wasCharting = useRef(false);
  // Return focus only after the modal has unmounted: while it is open the button is inert.
  useEffect(() => {
    if (!charting && wasCharting.current) chartButtonRef.current?.focus();
    wasCharting.current = charting;
  }, [charting]);
  const visible = expanded ? rows : rows.slice(0, TOP_N);
  // One precision per card, the most any row recorded, so 89.10 is not shown as 89.1 beside 88.95.
  const digits = Math.max(0, ...rows.map((row) => fractionDigits(row.value)));

  return (
    <article className="leaderboard-card" aria-labelledby={`${id}-title`}>
      <header className="leaderboard-card-header">
        <div>
          <h3 id={`${id}-title`}>
            {benchmark.display_name}
            {isArchived(benchmark) && <span className="benchmark-archived-marker">Archived</span>}
          </h3>
          <p>{benchmark.unit} · {directionLabel(benchmark.direction)}</p>
        </div>
        <div className="leaderboard-card-actions">
          {rows.length > 0 && (
            <button
              ref={chartButtonRef}
              type="button"
              className="benchmark-info-trigger leaderboard-chart-trigger"
              aria-label={`Chart ${benchmark.display_name}`}
              title="Show chart"
              onClick={() => setCharting(true)}
            >
              <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
                <path d="M2 14V8h3v6zm4.5 0V2h3v12zM11 14V5h3v9z" fill="currentColor" />
              </svg>
            </button>
          )}
          <BenchmarkInfoButton benchmark={benchmark} onOpen={onOpenInfo} />
        </div>
      </header>
      {rows.length === 0 ? (
        <p className="leaderboard-empty">No scores match these filters</p>
      ) : (
        <ol id={`${id}-list`} className="leaderboard-rows">
          {visible.map((row) => (
            <li key={row.key} className="leaderboard-row">
              <span className="leaderboard-rank">
                {row.rank ?? <><span aria-hidden="true">—</span><span className="sr-only">Not ranked</span></>}
              </span>
              <div className="leaderboard-main">
                <div className="leaderboard-label" data-tip={row.name || undefined}>{row.label}{row.badges}</div>
                {row.extra}
                <div className="leaderboard-bar-track">
                  <div className="leaderboard-bar" aria-hidden="true" style={{width: `${row.barPercent}%`}} />
                </div>
              </div>
              <button type="button" className="model-benchmark-score-button" aria-label={row.scoreAriaLabel} onClick={row.onSelectScore}>
                {row.value.toFixed(digits)} {row.unit}
              </button>
            </li>
          ))}
        </ol>
      )}
      {rows.length > TOP_N && (
        <button
          type="button"
          className="leaderboard-toggle"
          aria-expanded={expanded}
          aria-controls={`${id}-list`}
          onClick={() => setExpanded(!expanded)}
        >
          {expanded ? "Show less" : `Show all ${rows.length}`}
        </button>
      )}
      {charting && (
        <LeaderboardChart
          entry={entry}
          onClose={() => setCharting(false)}
        />
      )}
    </article>
  );
}

export function BenchmarkLeaderboard({
  entries,
  onOpenInfo,
}: {
  entries: LeaderboardEntry[];
  onOpenInfo: (benchmark: BenchmarkDefinition) => void;
}): ReactNode {
  const id = useId();
  return (
    <div className="leaderboard-sections">
      {groupBenchmarksByCategory(entries).map((group) => (
        <section key={group.category} className="leaderboard-section" aria-labelledby={`${id}-${group.category}`}>
          <h2 id={`${id}-${group.category}`}>{group.label} · {group.items.length}</h2>
          <div className="leaderboard-grid">
            {group.items.map((entry) => (
              <LeaderboardCard key={entry.benchmark.id} entry={entry} onOpenInfo={onOpenInfo} />
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
