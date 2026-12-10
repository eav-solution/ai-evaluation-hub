import {PrivateBenchmarkCatalog} from "@/components/PrivateBenchmarkCatalog";

export default function PrivateBenchmarksPage() {
  return (
    <div className="stack">
      <header className="page-header">
        <div>
          <p className="eyebrow">Owner-run evidence</p>
          <h1>Private benchmarks</h1>
          <p className="muted">Your own runs of the same benchmarks, by configuration.</p>
        </div>
      </header>
      <PrivateBenchmarkCatalog />
    </div>
  );
}
