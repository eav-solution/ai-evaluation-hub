"use client";

import {useEffect, useId, useRef, useState} from "react";
import type {ReactNode} from "react";

import {Bar, BarChart, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis} from "recharts";

import {BenchmarkInfoButton} from "@/components/BenchmarkInfoModal";
import {DetailsDialog} from "@/components/ModelBenchmarkDetails";
import {
  directionLabel,
  groupBenchmarksByCategory,
  isArchived,
  TIERS,
  type BenchmarkDefinition,
  type ModelTier,
} from "@/lib/model-benchmarks";

export type LeaderboardRow = {
  key: string;
  rank: number;
  /** Plain-text name, used as the axis label in the chart popup. */
  name: string;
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
    <span className="leaderboard-tier-badge" title={name}>
      <span aria-hidden="true">{letter}</span>
      <span className="sr-only">{name}</span>
    </span>
  );
}

/** Popup bar chart of every row of one benchmark, in ranked order. */
function LeaderboardChart({entry, onClose}: {entry: LeaderboardEntry; onClose: () => void}): ReactNode {
  const {benchmark, rows} = entry;
  const id = useId();
  return (
    <DetailsDialog labelledBy={`${id}-chart-title`} onClose={onClose}>
      <header className="model-benchmark-details-header">
        <div>
          <h2 id={`${id}-chart-title`}>{benchmark.display_name}</h2>
          <p className="leaderboard-chart-caption">{rows.length} shown · {benchmark.unit} · {directionLabel(benchmark.direction)}</p>
        </div>
        <button type="button" className="benchmark-details-close" onClick={onClose} aria-label="Close chart">Close</button>
      </header>
      <div className="leaderboard-chart" style={{height: rows.length * 30 + 40}}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={rows} layout="vertical" margin={{top: 0, right: 48, bottom: 0, left: 0}}>
            <XAxis type="number" tick={{fontSize: 11}} />
            <YAxis type="category" dataKey="name" width={190} interval={0} tick={{fontSize: 12}} />
            <Tooltip cursor={{fill: "#f3f4fb"}} formatter={(value) => [`${value} ${benchmark.unit}`, benchmark.display_name]} />
            <Bar dataKey="value" fill="var(--primary)" radius={[0, 4, 4, 0]} isAnimationActive={false}>
              <LabelList dataKey="value" position="right" fontSize={11} />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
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
              <span className="leaderboard-rank">{row.rank}</span>
              <div className="leaderboard-main">
                <div className="leaderboard-label">{row.label}{row.badges}</div>
                {row.extra}
                <div className="leaderboard-bar-track">
                  <div className="leaderboard-bar" aria-hidden="true" style={{width: `${row.barPercent}%`}} />
                </div>
              </div>
              <button type="button" className="model-benchmark-score-button" aria-label={row.scoreAriaLabel} onClick={row.onSelectScore}>
                {row.value} {row.unit}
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
