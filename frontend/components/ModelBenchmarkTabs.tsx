"use client";

import {usePathname, useRouter, useSearchParams} from "next/navigation";
import type {ReactNode} from "react";

import {ModelBenchmarkCatalog} from "@/components/ModelBenchmarkCatalog";
import {PrivateBenchmarkCatalog} from "@/components/PrivateBenchmarkCatalog";

export function ModelBenchmarkTabs(): ReactNode {
  const router = useRouter();
  const pathname = usePathname();
  const isPrivate = useSearchParams().get("tab") === "private";
  const select = (priv: boolean) => router.replace(priv ? `${pathname}?tab=private` : pathname);

  return (
    <div className="stack">
      <header className="page-header">
        <div>
          <p className="eyebrow">{isPrivate ? "Owner-run evidence" : "Provider-reported evidence"}</p>
          <h1>Model benchmarks</h1>
          <p className="muted">
            {isPrivate
              ? "Your own runs of the same benchmarks, by configuration."
              : "Compare one public benchmark at a time, with source and setup details."}
          </p>
        </div>
      </header>
      <div className="model-benchmark-view-tabs" role="tablist" aria-label="Benchmark source">
        <button type="button" role="tab" aria-selected={!isPrivate} onClick={() => select(false)}>Public</button>
        <button type="button" role="tab" aria-selected={isPrivate} onClick={() => select(true)}>Private</button>
      </div>
      {isPrivate ? <PrivateBenchmarkCatalog /> : <ModelBenchmarkCatalog />}
    </div>
  );
}
