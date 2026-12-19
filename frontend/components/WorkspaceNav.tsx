"use client";

import Link from "next/link";
import {usePathname, useRouter} from "next/navigation";
import {useEffect, useState} from "react";

import {api, clearToken} from "@/lib/api";

const groups = [
  {
    label: "Benchmarks",
    items: [
      ["Public benchmarks", "model-benchmarks"],
      ["Private benchmarks", "private-benchmarks"],
    ],
  },
  {
    label: "Evaluations",
    items: [
      ["Datasets", "datasets"],
      ["Runs", "runs"],
    ],
  },
  {label: "System", items: [["Settings", "settings"]]},
] as const;

export function WorkspaceNav({workspaceId}: {workspaceId: string}) {
  const path = usePathname();
  const router = useRouter();
  const [workspaces, setWorkspaces] = useState<{id: string; name: string}[]>([]);

  useEffect(() => {
    let cancelled = false;
    api<{id: string; name: string}[]>("/api/workspaces")
      .then((rows) => {
        if (!cancelled) setWorkspaces(rows);
      })
      .catch(() => undefined);
    return () => {
      cancelled = true;
    };
  }, []);

  function switchWorkspace(id: string) {
    // Keep the section (datasets, runs…) but drop ids that belong to this workspace.
    const section = path.split("/")[3] ?? "datasets";
    router.push(`/w/${id}/${section}`);
  }

  return (
    <aside className="sidebar">
      <Link className="brand" href={`/w/${workspaceId}/datasets`}>
        <span className="brand-mark">E</span>
        <span>AI Evaluation Hub</span>
      </Link>
      {workspaces.length > 0 && (
        <label className="workspace-switcher">
          Workspace
          <select value={workspaceId} onChange={(event) => switchWorkspace(event.target.value)}>
            {workspaces.map((workspace) => (
              <option key={workspace.id} value={workspace.id}>{workspace.name}</option>
            ))}
          </select>
        </label>
      )}
      <nav>
        {groups.map((group) => (
          <div className="nav-group" role="group" aria-labelledby={`nav-${group.label}`} key={group.label}>
            <p className="nav-group-label" id={`nav-${group.label}`}>
              {group.label}
            </p>
            {group.items.map(([label, segment]) => {
              const href = `/w/${workspaceId}/${segment}`;
              const active = path.startsWith(href);
              return (
                <Link className={active ? "active" : ""} href={href} key={segment} aria-current={active ? "page" : undefined}>
                  {label}
                </Link>
              );
            })}
          </div>
        ))}
      </nav>
      <button
        className="ghost logout"
        onClick={() => {
          clearToken();
          router.push("/login");
        }}
      >
        Sign out
      </button>
    </aside>
  );
}
