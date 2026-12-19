"use client";

import {useParams, useRouter} from "next/navigation";

import {RunReport} from "@/components/RunReport";

export default function ReportPage() {
  const {workspace, id} = useParams<{workspace: string; id: string}>();
  const router = useRouter();
  return (
    <RunReport
      workspaceId={workspace}
      runId={id}
      onDeleted={() => router.replace(`/w/${workspace}/runs`)}
    />
  );
}
