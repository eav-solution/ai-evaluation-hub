import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { GenerateWizard } from "@/components/GenerateWizard";
import { computeMaxCount } from "@/lib/generation";
import type { DocumentFile, GenerationJob, GenerationRecord } from "@/lib/types";

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

const documentFile: DocumentFile = {
  id: "doc-1",
  filename: "guide.md",
  format: "md",
  size_bytes: 100,
  char_count: 80,
  chunk_count: 2,
  created_at: "2026-07-11T00:00:00Z",
};

const completedJob: GenerationJob = {
  id: "job-1",
  name: "Generated dataset",
  document_ids: [documentFile.id],
  mode: "chunk",
  requested_count: 2,
  max_count: 6,
  generator_config: { provider: "openai", model: "gpt-4.1-mini" },
  options: { questions_per_chunk: 3, language: null },
  status: "completed",
  progress_done: 2,
  progress_total: 2,
  generated_count: 1,
  error: null,
  unit_errors: [],
  dataset_id: null,
  dataset_created: false,
  created_at: "2026-07-11T00:00:00Z",
  finished_at: "2026-07-11T00:01:00Z",
};

const runningJob: GenerationJob = {
  ...completedJob,
  status: "running",
  progress_done: 0,
  progress_total: 2,
  generated_count: 0,
  finished_at: null,
};

const generatedRecord: GenerationRecord = {
  id: "record-1",
  record_index: 0,
  question: "Original question",
  answer: "Original answer",
  contexts: ["Original context"],
  source: { document_id: documentFile.id, chunk_index: 0 },
  deleted: false,
};

describe("computeMaxCount", () => {
  it("multiplies total chunks by questions per chunk", () => {
    expect(computeMaxCount([2, 3], 3)).toBe(15);
  });
  it("clamps to the dataset row cap", () => {
    expect(computeMaxCount([4000], 3)).toBe(5000);
  });
  it("is zero with no documents", () => {
    expect(computeMaxCount([], 3)).toBe(0);
  });
});

describe("GenerateWizard", () => {
  afterEach(() => {
    cleanup();
    vi.useRealTimers();
  });

  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn(
        async () =>
          new Response("[]", {
            status: 200,
            headers: { "Content-Type": "application/json" },
          }),
      ),
    );
  });

  it("renders the source and configuration sections", async () => {
    render(<GenerateWizard workspaceId="ws-1" />);
    await waitFor(() => {
      expect(screen.getByText("1 · Source documents")).toBeDefined();
    });
    expect(screen.getByText("2 · Configure generation")).toBeDefined();
    expect(screen.getByText(/Number of records/i)).toBeDefined();
  });

  it("shows full-name selectable file cards and grouped settings", async () => {
    const longDocument = {
      ...documentFile,
      filename: "system-design-guide-for-evaluation-platform-v2-final.html",
      format: "html",
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([longDocument]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([]);
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    const { container } = render(<GenerateWizard workspaceId="ws-1" />);
    const filename = await screen.findByText(longDocument.filename);

    expect(filename).toHaveClass("document-name");
    expect(container.querySelector(".document-grid")).toBeInTheDocument();
    expect(screen.queryByText(/HTML ·/)).toBeNull();
    expect(screen.getByText("Content settings")).toBeInTheDocument();
    expect(screen.getByText("AI model")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("checkbox", { name: `Select ${longDocument.filename}` }));
    expect(filename.closest(".document-card")).toHaveClass("selected");
  });

  it("deletes a finished job after confirmation and refreshes the list", async () => {
    let jobs = [completedJob];
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(true);
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([]);
        if (path.endsWith("/generation-jobs") && !init?.method) return jsonResponse(jobs);
        if (path.endsWith(`/generation-jobs/${completedJob.id}`) && init?.method === "DELETE") {
          jobs = [];
          return new Response(null, { status: 204 });
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Delete generation job Generated dataset" }));

    expect(confirm).toHaveBeenCalledWith('Delete generation job "Generated dataset"?');
    await waitFor(() => {
      expect(screen.queryByText("Generated dataset")).not.toBeInTheDocument();
    });
    confirm.mockRestore();
  });

  it("shows a deletion error and keeps the finished job", async () => {
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(true);
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([]);
        if (path.endsWith("/generation-jobs") && !init?.method) return jsonResponse([completedJob]);
        if (path.endsWith(`/generation-jobs/${completedJob.id}`) && init?.method === "DELETE") {
          return jsonResponse({ detail: "Delete failed" }, 503);
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Delete generation job Generated dataset" }));

    expect(await screen.findByText("Delete failed")).toBeInTheDocument();
    expect(screen.getByText("Generated dataset")).toBeInTheDocument();
    confirm.mockRestore();
  });

  it("shows View progress and Cancel, but not Delete, for an active job", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([runningJob]);
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    expect(await screen.findByRole("button", { name: "View progress" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Cancel" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Delete generation job/ })).not.toBeInTheDocument();
  });

  it("blocks download until an in-flight edit resolves", async () => {
    let resolvePatch!: (response: Response) => void;
    const patchResponse = new Promise<Response>((resolve) => {
      resolvePatch = resolve;
    });
    const calls: string[] = [];
    vi.spyOn(URL, "createObjectURL").mockReturnValue("blob:mock");
    vi.spyOn(URL, "revokeObjectURL").mockImplementation(() => {});
    vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => {});
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([completedJob]);
        if (path.includes("/records?") && !init?.method) {
          return jsonResponse({ records: [generatedRecord], page: 1, page_size: 50, total: 1 });
        }
        if (path.includes("/records.csv")) {
          calls.push("download");
          return new Response("question,answer,contexts\n", { status: 200, headers: { "content-type": "text/csv" } });
        }
        if (init?.method === "PATCH") {
          calls.push("patch");
          return patchResponse;
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Review" }));
    const question = await screen.findByDisplayValue(generatedRecord.question);
    fireEvent.change(question, { target: { value: "Edited question" } });
    fireEvent.blur(question);

    const downloadBtn = screen.getByRole("button", { name: "Download CSV" });
    expect(downloadBtn).toBeDisabled();
    expect(calls).toEqual(["patch"]);

    await act(async () => {
      resolvePatch(jsonResponse({ ...generatedRecord, question: "Edited question" }));
      await patchResponse;
    });

    await waitFor(() => expect(downloadBtn).toBeEnabled());
    fireEvent.click(downloadBtn);
    await waitFor(() => expect(calls).toContain("download"));
  });

  it("clamps fractional and oversized launch values in the payload", async () => {
    let payload: Record<string, unknown> | undefined;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([documentFile]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs") && !init?.method) return jsonResponse([]);
        if (path.endsWith("/generation-jobs") && init?.method === "POST") {
          payload = JSON.parse(String(init.body));
          return jsonResponse({ ...completedJob, status: "pending", finished_at: null });
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("checkbox", { name: /guide\.md/ }));
    fireEvent.change(screen.getByLabelText("Job name"), { target: { value: "Job" } });
    fireEvent.click(screen.getByLabelText("LLM model"));
    fireEvent.click(screen.getByRole("option", { name: "gpt-4.1-mini" }));
    fireEvent.change(screen.getByLabelText("Questions per chunk"), { target: { value: "9.8" } });
    fireEvent.change(screen.getByLabelText(/Number of records/), { target: { value: "12.9" } });
    fireEvent.click(screen.getByRole("button", { name: /Generate .* records?$/ }));

    await waitFor(() => expect(payload).toBeDefined());
    expect(payload?.requested_count).toBe(10);
    expect(payload?.options).toEqual({ questions_per_chunk: 5, language: null });
  });

  it("normalizes empty and negative launch values in the payload", async () => {
    let payload: Record<string, unknown> | undefined;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([documentFile]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs") && !init?.method) return jsonResponse([]);
        if (path.endsWith("/generation-jobs") && init?.method === "POST") {
          payload = JSON.parse(String(init.body));
          return jsonResponse({ ...completedJob, status: "pending", finished_at: null });
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("checkbox", { name: /guide\.md/ }));
    fireEvent.change(screen.getByLabelText("Job name"), { target: { value: "Job" } });
    fireEvent.click(screen.getByLabelText("LLM model"));
    fireEvent.click(screen.getByRole("option", { name: "gpt-4.1-mini" }));
    fireEvent.change(screen.getByLabelText("Questions per chunk"), { target: { value: "" } });
    fireEvent.change(screen.getByLabelText(/Number of records/), { target: { value: "-3" } });
    fireEvent.click(screen.getByRole("button", { name: /Generate .* records?$/ }));

    await waitFor(() => expect(payload).toBeDefined());
    expect(payload?.requested_count).toBe(1);
    expect(payload?.options).toEqual({ questions_per_chunk: 1, language: null });
  });

  it("shows polling errors and clears them after a later successful tick", async () => {
    let polls = 0;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([runningJob]);
        if (path.endsWith(`/generation-jobs/${runningJob.id}`)) {
          polls += 1;
          return polls === 1
            ? jsonResponse({ detail: "Polling failed" }, 503)
            : jsonResponse({ ...runningJob, progress_done: 1 });
        }
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    const viewProgress = await screen.findByRole("button", { name: "View progress" });
    vi.useFakeTimers();
    fireEvent.click(viewProgress);

    await act(async () => vi.advanceTimersByTimeAsync(2000));
    expect(screen.getByText("Polling failed")).toBeInTheDocument();

    await act(async () => vi.advanceTimersByTimeAsync(2000));
    expect(polls).toBe(2);
    expect(screen.queryByText("Polling failed")).not.toBeInTheDocument();
  });

  it("never overlaps generation polling requests", async () => {
    let resolveFirst!: (response: Response) => void;
    const firstPoll = new Promise<Response>((resolve) => {
      resolveFirst = resolve;
    });
    let polls = 0;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([runningJob]);
        if (path.endsWith(`/generation-jobs/${runningJob.id}`)) {
          polls += 1;
          return polls === 1 ? firstPoll : jsonResponse(runningJob);
        }
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    const viewProgress = await screen.findByRole("button", { name: "View progress" });
    vi.useFakeTimers();
    fireEvent.click(viewProgress);

    await act(async () => vi.advanceTimersByTimeAsync(6000));
    expect(polls).toBe(1);
    await act(async () => resolveFirst(jsonResponse(runningJob)));
    await act(async () => vi.advanceTimersByTimeAsync(1999));
    expect(polls).toBe(1);
    await act(async () => vi.advanceTimersByTimeAsync(1));
    expect(polls).toBe(2);
  });

  it("shows cancel failures without leaving progress", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([runningJob]);
        if (path.endsWith("/cancel") && init?.method === "POST") {
          return jsonResponse({ detail: "Cancel failed" }, 503);
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "View progress" }));
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));

    expect(await screen.findByText("Cancel failed")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Cancel" })).toBeInTheDocument();
  });

  it("shows document delete failures and keeps the document", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([documentFile]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([]);
        if (path.endsWith(`/documents/${documentFile.id}`) && init?.method === "DELETE") {
          return jsonResponse({ detail: "Delete failed" }, 503);
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Delete guide.md" }));

    expect(await screen.findByText("Delete failed")).toBeInTheDocument();
    expect(screen.getByText(documentFile.filename)).toBeInTheDocument();
  });

  it("renders a cancelled progress state with a Back action", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([runningJob]);
        if (path.endsWith(`/generation-jobs/${runningJob.id}`)) {
          return jsonResponse({ ...runningJob, status: "cancelled" });
        }
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    const viewProgress = await screen.findByRole("button", { name: "View progress" });
    vi.useFakeTimers();
    fireEvent.click(viewProgress);
    expect(screen.getByRole("progressbar", { name: "Generation progress" })).toBeInTheDocument();

    await act(async () => vi.advanceTimersByTimeAsync(2000));
    expect(screen.getByRole("heading", { name: "Generation cancelled" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Back" })).toBeInTheDocument();
  });

  it("shows per-unit failures and accessible review controls", async () => {
    const job = {
      ...completedJob,
      unit_errors: [
        { unit: 3, error: "Invalid JSON" },
        { unit: 7, error: "Rate limited" },
      ],
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([job]);
        if (path.includes("/records?")) {
          return jsonResponse({ records: [generatedRecord], page: 1, page_size: 50, total: 1 });
        }
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Review" }));

    expect(await screen.findByText("Unit 3: Invalid JSON")).toBeInTheDocument();
    expect(screen.getByText("Unit 7: Rate limited")).toBeInTheDocument();
    expect(screen.getByLabelText("Question 1")).toBeInTheDocument();
    expect(screen.getByLabelText("Answer 1")).toBeInTheDocument();
    expect(screen.getByLabelText("Context 1 of record 1")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Download CSV" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Delete record 1" })).toBeInTheDocument();
  });

  it("shows per-unit errors on a failed generation job", async () => {
    const failedJob: GenerationJob = {
      ...runningJob,
      status: "failed",
      progress_done: 2,
      generated_count: 0,
      error: "All generation units failed",
      unit_errors: [
        { unit: 0, error: "Generator returned invalid JSON. Response excerpt: bad output" },
        { unit: 1, error: "Gateway timed out" },
      ],
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([runningJob]);
        if (path.endsWith(`/generation-jobs/${runningJob.id}`)) return jsonResponse(failedJob);
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    const viewProgress = await screen.findByRole("button", { name: "View progress" });
    vi.useFakeTimers();
    fireEvent.click(viewProgress);
    await act(async () => vi.advanceTimersByTimeAsync(2000));

    expect(screen.getByRole("heading", { name: "Generation failed" })).toBeInTheDocument();
    expect(screen.getByText("Unit 0: Generator returned invalid JSON. Response excerpt: bad output")).toBeInTheDocument();
    expect(screen.getByText("Unit 1: Gateway timed out")).toBeInTheDocument();
  });

  it("ignores stale record-page responses", async () => {
    const pending = new Map<number, (response: Response) => void>();
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([completedJob]);
        const match = path.match(/records\?page=(\d+)/);
        if (match) {
          const page = Number(match[1]);
          if (page === 1 && !pending.has(1)) {
            pending.set(1, () => undefined);
            return jsonResponse({ records: [generatedRecord], page: 1, page_size: 50, total: 101 });
          }
          return new Promise<Response>((resolve) => pending.set(page, resolve));
        }
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Review" }));
    expect(await screen.findByText("Page 1 / 3")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    await act(async () => pending.get(2)?.(jsonResponse({ records: [], page: 2, page_size: 50, total: 101 })));
    expect(await screen.findByText("Page 2 / 3")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    fireEvent.click(screen.getByRole("button", { name: "Previous" }));
    await act(async () => pending.get(1)?.(jsonResponse({ records: [generatedRecord], page: 1, page_size: 50, total: 101 })));
    expect(await screen.findByText("Page 1 / 3")).toBeInTheDocument();
    await act(async () => pending.get(3)?.(jsonResponse({ records: [], page: 3, page_size: 50, total: 101 })));
    expect(screen.getByText("Page 1 / 3")).toBeInTheDocument();
  });

  it("labels upload and separates document selection from deletion", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([documentFile]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([]);
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    expect(await screen.findByLabelText("Upload documents")).toHaveAttribute("type", "file");
    // The document list arrives after the upload input renders.
    const checkbox = await screen.findByRole("checkbox", { name: /guide\.md/ });
    expect(checkbox.closest("label")?.querySelector("button")).toBeNull();
    expect(screen.getByRole("button", { name: "Delete guide.md" })).toBeInTheDocument();
  });

  it("uploads documents one per request and reports each failed file", async () => {
    const posted: string[][] = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents") && init?.method === "POST") {
          const names = (init.body as FormData).getAll("files").map((file) => (file as File).name);
          posted.push(names);
          if (names[0] === "big.pdf") return jsonResponse({ detail: "Request too large" }, 413);
          return jsonResponse([{ ...documentFile, id: "doc-2", filename: names[0] }], 201);
        }
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([]);
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );
    const user = userEvent.setup();
    render(<GenerateWizard workspaceId="ws-1" />);
    await user.upload(await screen.findByLabelText("Upload documents"), [
      new File(["x"], "big.pdf", { type: "application/pdf" }),
      new File(["y"], "notes.md", { type: "text/markdown" }),
    ]);

    expect(await screen.findByText("big.pdf: Request too large")).toBeInTheDocument();
    expect(posted).toEqual([["big.pdf"], ["notes.md"]]);
    expect(screen.getByRole("checkbox", { name: /notes\.md/ })).toBeChecked();
  });

  it("keeps a failed edit blocking download after another edit succeeds", async () => {
    let answerSaved = false;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([completedJob]);
        if (path.includes("/records?") && !init?.method) {
          return jsonResponse({ records: [generatedRecord], page: 1, page_size: 50, total: 1 });
        }
        if (init?.method === "PATCH") {
          const body = JSON.parse(String(init.body));
          if (body.question) return jsonResponse({ detail: "Edit failed" }, 503);
          answerSaved = true;
          return jsonResponse({ ...generatedRecord, answer: body.answer });
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Review" }));
    const question = await screen.findByDisplayValue(generatedRecord.question);
    fireEvent.change(question, { target: { value: "Edited question" } });
    fireEvent.blur(question);
    expect(await screen.findByText("Edit failed")).toBeInTheDocument();

    const answer = screen.getByDisplayValue(generatedRecord.answer);
    fireEvent.change(answer, { target: { value: "Edited answer" } });
    fireEvent.blur(answer);
    await waitFor(() => expect(answerSaved).toBe(true));

    expect(screen.getByRole("button", { name: "Download CSV" })).toBeDisabled();
  });

  it("serializes same-field edits in server order", async () => {
    const requests: { body: Record<string, unknown>; resolve: (response: Response) => void }[] = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([completedJob]);
        if (path.includes("/records?") && !init?.method) {
          return jsonResponse({ records: [generatedRecord], page: 1, page_size: 50, total: 1 });
        }
        if (init?.method === "PATCH") {
          return new Promise<Response>((resolve) => {
            requests.push({ body: JSON.parse(String(init.body)), resolve });
          });
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Review" }));
    const question = await screen.findByLabelText("Question 1");
    fireEvent.change(question, { target: { value: "First edit" } });
    fireEvent.blur(question);
    fireEvent.change(question, { target: { value: "Second edit" } });
    fireEvent.blur(question);
    expect(requests.map((request) => request.body)).toEqual([{ question: "First edit" }]);

    await act(async () => {
      requests[0].resolve(jsonResponse({ ...generatedRecord, question: "First edit" }));
    });
    await waitFor(() => expect(requests).toHaveLength(2));
    expect(requests[1].body).toEqual({ question: "Second edit" });
    await act(async () => {
      requests[1].resolve(jsonResponse({ ...generatedRecord, question: "Second edit" }));
    });

    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Download CSV" })).toBeEnabled();
    });
  });

  it("keeps each field from its own response when edits resolve out of order", async () => {
    const requests: { body: Record<string, unknown>; resolve: (response: Response) => void }[] = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([completedJob]);
        if (path.includes("/records?") && !init?.method) {
          return jsonResponse({ records: [generatedRecord], page: 1, page_size: 50, total: 1 });
        }
        if (init?.method === "PATCH") {
          return new Promise<Response>((resolve) => {
            requests.push({ body: JSON.parse(String(init.body)), resolve });
          });
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );
    const user = userEvent.setup();
    render(<GenerateWizard workspaceId="ws-1" />);
    await user.click(await screen.findByRole("button", { name: "Review" }));
    const answer = await screen.findByLabelText("Answer 1");
    await user.clear(answer);
    await user.type(answer, "Edited answer");
    await user.click(screen.getByRole("button", { name: "Delete record 1" }));
    expect(requests.map((request) => request.body)).toEqual([
      { answer: "Edited answer" },
      { deleted: true },
    ]);

    // The server applied the answer first, so its response predates the delete
    // but arrives last.
    await act(async () => {
      requests[1].resolve(jsonResponse({ ...generatedRecord, answer: "Edited answer", deleted: true }));
    });
    await act(async () => {
      requests[0].resolve(jsonResponse({ ...generatedRecord, answer: "Edited answer" }));
    });
    expect(screen.getByRole("button", { name: "Restore record 1" })).toBeInTheDocument();
  });

  it("queues a server-value revert behind an in-flight edit", async () => {
    const requests: { body: Record<string, unknown>; resolve: (response: Response) => void }[] = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([completedJob]);
        if (path.includes("/records?") && !init?.method) {
          return jsonResponse({ records: [generatedRecord], page: 1, page_size: 50, total: 1 });
        }
        if (init?.method === "PATCH") {
          return new Promise<Response>((resolve) => {
            requests.push({ body: JSON.parse(String(init.body)), resolve });
          });
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Review" }));
    const question = await screen.findByLabelText("Question 1");
    fireEvent.change(question, { target: { value: "Temporary edit" } });
    fireEvent.blur(question);
    fireEvent.change(question, { target: { value: generatedRecord.question } });
    fireEvent.blur(question);
    expect(requests.map((request) => request.body)).toEqual([{ question: "Temporary edit" }]);

    await act(async () => {
      requests[0].resolve(jsonResponse({ ...generatedRecord, question: "Temporary edit" }));
    });
    await waitFor(() => expect(requests).toHaveLength(2));
    expect(requests[1].body).toEqual({ question: generatedRecord.question });
    await act(async () => {
      requests[1].resolve(jsonResponse(generatedRecord));
    });
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Download CSV" })).toBeEnabled();
    });
  });

  it("clears text and context failures when reverted to server values", async () => {
    let patchCalls = 0;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([{ id: "conn-openai", name: "OpenAI", connection_type: "openai", base_url: null, has_key: true, key_hint: "…key" }]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([completedJob]);
        if (path.includes("/records?") && !init?.method) {
          return jsonResponse({ records: [generatedRecord], page: 1, page_size: 50, total: 1 });
        }
        if (init?.method === "PATCH") {
          patchCalls += 1;
          return jsonResponse({ detail: "Edit failed" }, 503);
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Review" }));

    const question = await screen.findByLabelText("Question 1");
    fireEvent.change(question, { target: { value: "Bad question edit" } });
    fireEvent.blur(question);
    expect(await screen.findByText("Edit failed")).toBeInTheDocument();
    fireEvent.change(question, { target: { value: generatedRecord.question } });
    fireEvent.blur(question);
    expect(screen.queryByText("Edit failed")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Download CSV" })).toBeEnabled();

    const contexts = screen.getByLabelText("Context 1 of record 1");
    fireEvent.change(contexts, { target: { value: "Bad context edit" } });
    fireEvent.blur(contexts);
    expect(await screen.findByText("Edit failed")).toBeInTheDocument();
    fireEvent.change(contexts, { target: { value: generatedRecord.contexts[0] } });
    fireEvent.blur(contexts);

    expect(screen.queryByText("Edit failed")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Download CSV" })).toBeEnabled();
    expect(patchCalls).toBe(2);
  });

  it("keeps a multi-paragraph context whole and restores blank edits visibly", async () => {
    const user = userEvent.setup();
    const record = { ...generatedRecord, contexts: ["A\n\nB", "C"] };
    const patches: unknown[] = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request, init?: RequestInit) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([completedJob]);
        if (path.includes("/records?") && !init?.method) {
          return jsonResponse({ records: [record], page: 1, page_size: 50, total: 1 });
        }
        if (init?.method === "PATCH") {
          const body = JSON.parse(String(init.body));
          patches.push(body);
          return jsonResponse({ ...record, ...body });
        }
        throw new Error(`Unexpected request: ${init?.method ?? "GET"} ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    await user.click(await screen.findByRole("button", { name: "Review" }));
    const first = await screen.findByLabelText("Context 1 of record 1");
    const second = screen.getByLabelText("Context 2 of record 1");
    expect(first).toHaveValue("A\n\nB");

    // Tabbing through unchanged contexts saves nothing.
    await user.click(first);
    await user.tab();
    await user.tab();
    expect(patches).toEqual([]);

    // A blank context is restored with a message, not silently dropped.
    await user.clear(second);
    await user.tab();
    expect(second).toHaveValue("C");
    expect(screen.getByText("A context cannot be blank; the saved text was restored.")).toBeInTheDocument();
    expect(patches).toEqual([]);

    await user.type(second, " more");
    await user.tab();
    await waitFor(() => expect(patches).toEqual([{ contexts: ["A\n\nB", "C more"] }]));
  });

  it("shows a searchable model selector for a custom connection", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([]);
        if (path.endsWith("/provider-connections"))
          return jsonResponse([
            { id: "conn-custom", name: "Gateway", connection_type: "openai_compatible", base_url: "http://gateway/v1", has_key: false, key_hint: null },
          ]);
        if (path.endsWith("/models"))
          return jsonResponse({ models: ["chat-a", "chat-b"] });
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByLabelText("LLM model"));
    expect(screen.getByRole("searchbox", { name: "Search models" })).toBeInTheDocument();
  });

  it("downloads a completed job's CSV directly from history", async () => {
    vi.spyOn(URL, "createObjectURL").mockReturnValue("blob:mock");
    vi.spyOn(URL, "revokeObjectURL").mockImplementation(() => {});
    const clickSpy = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => {});
    let csvRequested = false;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([completedJob]);
        if (path.includes("/records.csv")) {
          csvRequested = true;
          return new Response("question,answer,contexts\n", { status: 200, headers: { "content-type": "text/csv" } });
        }
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Download CSV" }));

    await waitFor(() => expect(csvRequested).toBe(true));
    expect(clickSpy).toHaveBeenCalled();
  });

  it("shows why a history download failed", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string | URL | Request) => {
        const path = String(input);
        if (path.endsWith("/documents")) return jsonResponse([]);
        if (path.endsWith("/provider-connections")) return jsonResponse([]);
        if (path.endsWith("/generation-jobs")) return jsonResponse([completedJob]);
        if (path.includes("/records.csv")) return new Response("", { status: 500 });
        throw new Error(`Unexpected request: GET ${path}`);
      }),
    );

    render(<GenerateWizard workspaceId="ws-1" />);
    fireEvent.click(await screen.findByRole("button", { name: "Download CSV" }));

    expect(await screen.findByText(/Download failed/)).toBeInTheDocument();
  });
});
