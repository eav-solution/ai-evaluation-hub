"use client";

import {useId, useState} from "react";
import type {ReactNode} from "react";

import {BenchmarkInfoButton} from "@/components/BenchmarkInfoModal";
import {
  directionLabel,
  groupBenchmarksByCategory,
  isArchived,
  type BenchmarkDefinition,
  type ModelTier,
} from "@/lib/model-benchmarks";

export type LeaderboardRow = {
  key: string;
  rank: number;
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

const TIERS: Record<ModelTier, {letter: string; name: string}> = {
  frontier: {letter: "F", name: "Frontier"},
  mid_range: {letter: "M", name: "Mid-range"},
  lite: {letter: "L", name: "Lite"},
};

export function TierBadge({tier}: {tier: ModelTier}): ReactNode {
  const {letter, name} = TIERS[tier];
  return (
    <span className="leaderboard-tier-badge" title={name}>
      <span aria-hidden="true">{letter}</span>
      <span className="sr-only">{name}</span>
    </span>
  );
}

function LeaderboardCard({entry, onOpenInfo}: {entry: LeaderboardEntry; onOpenInfo: (b: BenchmarkDefinition) => void}): ReactNode {
  const {benchmark, rows} = entry;
  const id = useId();
  const [expanded, setExpanded] = useState(false);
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
        <BenchmarkInfoButton benchmark={benchmark} onOpen={onOpenInfo} />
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
