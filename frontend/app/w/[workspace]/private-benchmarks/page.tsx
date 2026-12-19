import {PrivateBenchmarkCatalog} from "@/components/PrivateBenchmarkCatalog";

export default function PrivateBenchmarksPage() {
  return (
    <div className="stack">
      <header className="page-header">
        <div>
          <p className="eyebrow">Results run outside the hub</p>
          <h1>Private benchmarks</h1>
          <p className="muted">A fixed catalog of benchmark results checked into the repository, shown by run configuration beside the public score. It is the same for every user and is not your run history.</p>
        </div>
      </header>
      <PrivateBenchmarkCatalog />
    </div>
  );
}
