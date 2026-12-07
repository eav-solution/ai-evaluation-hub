"use client";

import Link from "next/link";
import {usePathname, useRouter} from "next/navigation";

import {clearToken} from "@/lib/api";

const groups = [
  {
    label: "Benchmarks",
    items: [
      ["Model Benchmarks", "model-benchmarks"],
      ["Reasoning Benchmark", "reasoning-benchmarks"],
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
  return (
    <aside className="sidebar">
      <Link className="brand" href={`/w/${workspaceId}/datasets`}>
        <span className="brand-mark">E</span>
        <span>EvalHub</span>
      </Link>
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
