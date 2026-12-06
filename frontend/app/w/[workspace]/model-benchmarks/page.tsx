import {Suspense} from "react";

import {ModelBenchmarkTabs} from "@/components/ModelBenchmarkTabs";

export default function ModelBenchmarksPage() {
  return (
    <Suspense fallback={null}>
      <ModelBenchmarkTabs />
    </Suspense>
  );
}
