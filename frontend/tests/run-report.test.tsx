import type {PropsWithChildren} from "react";
import {act, fireEvent, render, screen, waitFor, within} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {afterEach, beforeEach, describe, expect, it, vi} from "vitest";

import {RunReport, metricLabel} from "@/components/RunReport";
import {api, download, getToken} from "@/lib/api";
import type {Metric, Run, RunResultDetail} from "@/lib/types";

vi.mock("@/lib/api", () => ({api: vi.fn(), download: vi.fn(), getToken: vi.fn()}));
vi.mock("recharts", () => {
  const Box = ({children}: PropsWithChildren) => <div>{children}</div>;
  const Chart = ({children, data}: PropsWithChildren<{data?: unknown}>) => (
    <div data-testid="bar-chart" data-points={JSON.stringify(data ?? [])}>{children}</div>
  );
  const Empty = () => null;
  return {
    ResponsiveContainer: Box,
    BarChart: Chart,
    RadarChart: Chart,
    Bar: Empty,
    CartesianGrid: Empty,
    PolarAngleAxis: Empty,
    PolarGrid: Empty,
    PolarRadiusAxis: Empty,
    Radar: Empty,
    Tooltip: Empty,
    XAxis: Empty,
    YAxis: Empty,
  };
});

const mockedApi = vi.mocked(api);
const mockedGetToken = vi.mocked(getToken);
const metric: Metric = {
  key: "ragas.faithfulness",
  revision: "1",
  framework: "ragas",
  category: "rag",
  family: "generation",
  display_name: "Faithfulness",
  description: "Groundedness",
  sample_kind: "single_turn",
  requires: ["contexts"],
  resources: ["judge"],
  config_schema: {type: "object"},
  default_config: {threshold: null},
  recommended: true,
  info: {
    meaning: "Claims must be grounded.",
    score_direction: "higher_is_better",
    calculation_steps: ["Extract claims.", "Verify claims."],
    formula: "supported / total",
    examples: [
      {title: "Good", inputs: [{label: "Answer", value: "Good"}], checks: [{outcome: "pass", text: "Supported"}], result: "1.00"},
      {title: "Bad", inputs: [{label: "Answer", value: "Bad"}], checks: [{outcome: "fail", text: "Unsupported"}], result: "0.00"},
    ],
    improvement_tips: [{area: "Generation", text: "Ground the answer."}],
    required_data: ["input", "actual_output", "contexts"],
  },
};

const run: Run = {
  id: "run-1",
  dataset_id: "dataset-1",
  artifact_id: null,
  name: "RAG benchmark",
  mode: "static",
  metric_config: {metrics: [{key: metric.key, threshold: 0.5}]},
  judge_config: {model: "judge"},
  status: "completed",
  progress_done: 1,
  progress_total: 1,
  error: null,
  created_at: "2026-07-13T00:00:00Z",
  finished_at: "2026-07-13T00:01:00Z",
  summaries: [{
    metric_key: metric.key,
    mean: 0.8,
    min: 0.8,
    max: 0.8,
    p50: 0.8,
    pass_rate: 1,
    threshold: 0.5,
    scored_count: 1,
    errored_count: 0,
  }],
};

beforeEach(() => {
  mockedApi.mockReset();
  mockedGetToken.mockReturnValue("report-token");
  Object.defineProperty(HTMLDialogElement.prototype, "showModal", {
    configurable: true,
    value: vi.fn(function (this: HTMLDialogElement) {
      this.setAttribute("open", "");
    }),
  });
  Object.defineProperty(HTMLDialogElement.prototype, "close", {
    configurable: true,
    value: vi.fn(function (this: HTMLDialogElement) {
      this.removeAttribute("open");
      this.dispatchEvent(new Event("close"));
    }),
  });
});

function mockReportApi(
  catalog: Promise<Metric[]>,
  nextRun: Run = run,
  results: RunResultDetail[] = [],
) {
  mockedApi.mockImplementation((path: string) => {
    if (path === "/api/metrics") return catalog as never;
    if (path.includes("/results?")) return Promise.resolve(resultPage(results)) as never;
    const detail = results.find((row) => path.endsWith(`/results/${row.id}`));
    if (detail) return Promise.resolve(detail) as never;
    return Promise.resolve(nextRun) as never;
  });
}

// What GET /results returns: rows without their details, plus paging data.
function resultPage(results: RunResultDetail[], total = results.length) {
  return {
    results: results.map(({details, ...row}) => ({
      ...row,
      has_details: Boolean(details && Object.keys(details).length),
    })),
    total,
    limit: 100,
    offset: 0,
    score_buckets: [0, 0, 0, 0, results.length],
  };
}

afterEach(() => {
  vi.useRealTimers();
});

const toxicity: Metric = {
  ...metric,
  key: "deepeval.toxicity",
  framework: "deepeval",
  display_name: "Toxicity",
  info: {...metric.info, score_direction: "lower_is_better"},
};

function result(row_index: number, input: string, score: number | null): RunResultDetail {
  return {
    id: `result-${row_index}`,
    row_index,
    input,
    expected: null,
    actual: "answer",
    contexts: null,
    scores: {
      [toxicity.key]: {score, reason: null, passed: score === null ? null : score < 0.5, error: null},
    },
    error: null,
    latency_ms: 10,
    details: null,
    usage: null,
    estimated_cost: null,
  };
}

describe("metricLabel", () => {
  it("prefers the catalog display name", () => {
    const map = new Map<string, Metric>([[metric.key, metric]]);
    expect(metricLabel(map, metric.key)).toBe("Faithfulness");
  });

  it("falls back to the raw key when the metric is missing", () => {
    expect(metricLabel(new Map(), "ragas.faithfulness")).toBe("ragas.faithfulness");
  });
});

describe("RunReport metric information", () => {
  it("renders typed multimodal blocks through authenticated object URLs", async () => {
    const createObjectURL = vi.fn(() => "blob:mock");
    const revokeObjectURL = vi.fn();
    Object.defineProperty(URL, "createObjectURL", {configurable: true, value: createObjectURL});
    Object.defineProperty(URL, "revokeObjectURL", {configurable: true, value: revokeObjectURL});
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      blob: () => Promise.resolve(new Blob(["image"])),
    });
    vi.stubGlobal("fetch", fetchMock);
    const multimodalResult: RunResultDetail = {
      ...result(0, "Describe the chart", 1),
      actual: "Revenue rises.",
      details: {
        sample: {
          kind: "multimodal",
          input: [
            {type: "text", text: "Describe the chart"},
            {type: "image", asset_id: "asset-input"},
          ],
          actual_output: [{type: "text", text: "Revenue rises."}],
          normalizer_revision: "1",
        },
      },
    };
    mockReportApi(Promise.resolve([metric]), run, [multimodalResult]);
    const {unmount} = render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    expect(fetchMock).not.toHaveBeenCalled();
    const metadataSummary = await screen.findByText("Result metadata");
    fireEvent.click(metadataSummary);
    expect(await screen.findByText("Input blocks")).toBeInTheDocument();
    expect(screen.getByText("Output blocks")).toBeInTheDocument();
    expect(screen.getAllByText("Describe the chart")).toHaveLength(2);
    expect(screen.getAllByText("Revenue rises.")).toHaveLength(2);
    const image = await screen.findByRole("img", {name: "Input image 1"});
    expect(image).toHaveAttribute("src", "blob:mock");
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/workspaces/workspace-1/assets/asset-input",
      {
        headers: {Authorization: "Bearer report-token"},
        signal: expect.any(AbortSignal),
      },
    );

    fireEvent.click(metadataSummary);
    expect(screen.queryByRole("img", {name: "Input image 1"})).not.toBeInTheDocument();
    expect(revokeObjectURL).toHaveBeenCalledWith("blob:mock");

    unmount();
  });

  it("opens catalog information from a summary card", async () => {
    mockReportApi(Promise.resolve([metric]));
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    fireEvent.click(await screen.findByRole("button", {name: "About Faithfulness"}));
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.getByText("Claims must be grounded.")).toBeInTheDocument();
  });

  it("sorts lower-is-better scores while keeping missing values last", async () => {
    const toxicityRun: Run = {
      ...run,
      metric_config: {metrics: [{key: toxicity.key, threshold: 0.5}]},
      progress_done: 3,
      progress_total: 3,
      summaries: [
        {
          metric_key: toxicity.key,
          mean: 0.1,
          min: 0.1,
          max: 0.8,
          p50: 0.1,
          pass_rate: 0.5,
          threshold: 0.5,
          scored_count: 2,
          errored_count: 1,
        },
      ],
    };
    mockReportApi(Promise.resolve([toxicity]), toxicityRun, [
      result(2, "low", 0.1),
      result(1, "high", 0.8),
      result(0, "missing", null),
    ]);
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    fireEvent.change(screen.getByLabelText("Sort by"), {target: {value: toxicity.key}});
    await waitFor(() =>
      expect(mockedApi).toHaveBeenCalledWith(
        `/api/workspaces/workspace-1/runs/run-1/results?limit=100&offset=0&sort=${toxicity.key}`,
      ),
    );
    // The server orders the page; the table keeps that order.
    const rows = screen.getAllByRole("row").slice(1);
    expect(within(rows[0]).getByText("low")).toBeInTheDocument();
    expect(within(rows[1]).getByText("high")).toBeInTheDocument();
    expect(within(rows[2]).getByText("missing")).toBeInTheDocument();
    expect(screen.getByText("Lower is better")).toBeInTheDocument();
    const comparison = JSON.parse(
      screen.getAllByTestId("bar-chart")[0].getAttribute("data-points")!,
    );
    expect(comparison[0]).toMatchObject({raw_mean: 0.1, comparison_score: 0.9});
    expect(screen.getAllByText("0.100")).toHaveLength(2);
  });

  it("shows unknown direction without normalizing historical metrics", async () => {
    mockReportApi(Promise.resolve([]));
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    expect(screen.getByText("Direction unavailable")).toBeInTheDocument();
    const comparison = JSON.parse(
      screen.getAllByTestId("bar-chart")[0].getAttribute("data-points")!,
    );
    expect(comparison).toEqual([]);
  });

  it("keeps report results usable when the catalog fails", async () => {
    mockReportApi(Promise.reject(new Error("catalog unavailable")));
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    expect(await screen.findByText("RAG benchmark")).toBeInTheDocument();
    expect(screen.getByText("0.800")).toBeInTheDocument();
    await waitFor(() => expect(mockedApi).toHaveBeenCalledWith("/api/metrics"));
    expect(screen.queryByRole("button", {name: "About Faithfulness"})).not.toBeInTheDocument();
    expect(screen.queryByText("catalog unavailable")).not.toBeInTheDocument();
  });

  it("omits information for a historical metric missing from the catalog", async () => {
    mockReportApi(Promise.resolve([]));
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    expect(await screen.findByText("RAG benchmark")).toBeInTheDocument();
    await waitFor(() => expect(mockedApi).toHaveBeenCalledWith("/api/metrics"));
    expect(screen.queryByRole("button", {name: "About Faithfulness"})).not.toBeInTheDocument();
  });

  it("shows trusted context, details, usage, and cost in a row drill-down", async () => {
    const enriched: RunResultDetail = {
      id: "result-enriched",
      row_index: 0,
      input: "question",
      expected: null,
      actual: "answer",
      contexts: ["retrieved document"],
      scores: {
        [metric.key]: {score: 0.8, reason: "Grounded", passed: true, error: null},
      },
      error: null,
      latency_ms: 12,
      details: {sample: {context: ["trusted fact"]}, provider: {request_id: "req-1"}},
      usage: {input_tokens: 12, output_tokens: 4},
      estimated_cost: 0.0012,
    };
    mockReportApi(Promise.resolve([metric]), run, [enriched]);
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    const summary = await screen.findByText("Result metadata");
    fireEvent.click(summary);
    const drilldown = summary.closest("details");
    expect(drilldown).not.toBeNull();
    expect(await within(drilldown as HTMLElement).findByText("Trusted context")).toBeInTheDocument();
    expect(within(drilldown as HTMLElement).getAllByText(/trusted fact/)).toHaveLength(2);
    expect(within(drilldown as HTMLElement).getByText("Details")).toBeInTheDocument();
    expect(within(drilldown as HTMLElement).getByText("Usage")).toBeInTheDocument();
    expect(within(drilldown as HTMLElement).getByText("Estimated cost")).toBeInTheDocument();
    expect(within(drilldown as HTMLElement).getByText("$0.001200")).toBeInTheDocument();
  });

  it("shows typed agent trace and tool sections without duplicating them in Details", async () => {
    const agentResult: RunResultDetail = {
      ...result(0, "book a flight", 1),
      details: {
        sample: {
          kind: "agent_trace",
          agent_trace: [{type: "tool", name: "book_flight", output: "confirmed"}],
          tools_called: [{name: "book_flight", arguments: {flight: "VN1"}}],
          expected_tools: [{name: "book_flight"}],
          metadata: {session_id: "session-1"},
        },
        provider: {request_id: "req-agent-1"},
      },
    };
    mockReportApi(Promise.resolve([metric]), run, [agentResult]);
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    const summary = await screen.findByText("Result metadata");
    fireEvent.click(summary);
    const drilldown = summary.closest("details") as HTMLElement;
    expect(await within(drilldown).findByText("Agent trace")).toBeInTheDocument();
    expect(within(drilldown).getByText("Tools called")).toBeInTheDocument();
    expect(within(drilldown).getByText("Expected tools")).toBeInTheDocument();
    expect(within(drilldown).getByText("Details")).toBeInTheDocument();
    expect(within(drilldown).getAllByText(/book_flight/)).toHaveLength(3);
    expect(within(drilldown).getByText(/session_id/)).toBeInTheDocument();
    expect(within(drilldown).getByText(/req-agent-1/)).toBeInTheDocument();
  });

  it("shows typed conversation and MCP sections", async () => {
    const conversationResult: RunResultDetail = {
      ...result(0, "Where is my order?", 1),
      actual: "It ships tomorrow.",
      details: {
        sample: {
          kind: "conversation",
          turns: [
            {role: "user", content: "Where is my order?"},
            {role: "assistant", content: "It ships tomorrow."},
          ],
          chatbot_role: "support agent",
          conversation_context: ["Orders may ship the next business day."],
          mcp_metadata: {servers: [{server_name: "orders"}]},
          mcp_events: [{type: "tool", name: "lookup_order", payload: {}}],
          metadata: {},
          tags: [],
          source: null,
          normalizer_revision: "1",
        },
      },
    };
    mockReportApi(Promise.resolve([metric]), run, [conversationResult]);
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    const summary = await screen.findByText("Result metadata");
    fireEvent.click(summary);
    const drilldown = summary.closest("details") as HTMLElement;
    expect(await within(drilldown).findByText("Turns")).toBeInTheDocument();
    expect(within(drilldown).getByText("Chatbot role")).toBeInTheDocument();
    expect(within(drilldown).getByText("support agent")).toBeInTheDocument();
    expect(within(drilldown).getByText("Conversation context")).toBeInTheDocument();
    expect(
      within(drilldown).getByText(/Orders may ship the next business day/),
    ).toBeInTheDocument();
    expect(within(drilldown).getByText("MCP events")).toBeInTheDocument();
    expect(within(drilldown).getByText(/lookup_order/)).toBeInTheDocument();
    expect(within(drilldown).getByText("Details")).toBeInTheDocument();
    expect(within(drilldown).getByText(/orders/)).toBeInTheDocument();
  });

  it("does not show an empty metadata drill-down for historical rows", async () => {
    mockReportApi(Promise.resolve([metric]), run, [
      {...result(0, "legacy", 0.8), details: {}},
    ]);
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    expect(screen.queryByText("Result metadata")).not.toBeInTheDocument();
  });

  it("omits empty normalizer boilerplate from agent report details", async () => {
    const agentResult: RunResultDetail = {
      ...result(0, "search", 1),
      details: {
        sample: {
          kind: "agent_trace",
          agent_trace: [{type: "tool", name: "search"}],
          tools_called: [],
          expected_tools: [],
          metadata: {},
          tags: [],
          source: {row_index: 0, event_id: null, external_id: null},
          normalizer_revision: "1",
        },
      },
    };
    mockReportApi(Promise.resolve([metric]), run, [agentResult]);
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    fireEvent.click(await screen.findByText("Result metadata"));
    expect(await screen.findByText("Agent trace")).toBeInTheDocument();
    expect(screen.queryByText("Details")).not.toBeInTheDocument();
  });

  it("shows in-flight work as pending, not as a failure", async () => {
    const runningRun: Run = {
      ...run,
      status: "running",
      metric_config: {metrics: [{key: toxicity.key, threshold: 0.5}]},
      summaries: [],
    };
    const calling: RunResultDetail = {
      ...result(0, "calling", null),
      actual: null,
      scores: {},
      latency_ms: null,
      in_progress: true,
    };
    const scoring: RunResultDetail = {
      ...result(1, "scoring", null),
      scores: {
        [toxicity.key]: {score: null, reason: null, passed: null, error: null, in_progress: true},
      },
    };
    mockReportApi(Promise.resolve([toxicity]), runningRun, [calling, scoring]);
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    expect(await screen.findByText("Calling endpoint…")).toBeInTheDocument();
    expect(screen.getByText("Scoring…")).toBeInTheDocument();
  });
});

describe("RunReport polling and paging", () => {
  const running: Run = {...run, status: "running", progress_done: 1, progress_total: 3};

  it("refetches rows only when the run progresses, and keeps polling after a failure", async () => {
    vi.useFakeTimers();
    const runs = [
      Promise.resolve(running),
      Promise.reject(new Error("Gateway timeout")),
      Promise.resolve(running),
      Promise.resolve({...running, status: "completed", progress_done: 3} as Run),
    ];
    runs[1].catch(() => undefined);
    mockedApi.mockImplementation((path: string) => {
      if (path === "/api/metrics") return Promise.resolve([metric]) as never;
      if (path.includes("/results?")) return Promise.resolve(resultPage([result(0, "first", 0.9)])) as never;
      return (runs.shift() ?? Promise.resolve(running)) as never;
    });
    const resultCalls = () => mockedApi.mock.calls.filter(([path]) => path.includes("/results?")).length;
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await act(async () => {});
    expect(screen.getByText("1/3 rows")).toBeInTheDocument();
    expect(resultCalls()).toBe(1);

    await act(async () => {
      await vi.advanceTimersByTimeAsync(2000);
    });
    expect(screen.getByText("Gateway timeout")).toBeInTheDocument();

    await act(async () => {
      await vi.advanceTimersByTimeAsync(5000);
    });
    expect(screen.queryByText("Gateway timeout")).not.toBeInTheDocument();
    expect(resultCalls()).toBe(1); // same progress: no new rows to fetch

    await act(async () => {
      await vi.advanceTimersByTimeAsync(2000);
    });
    expect(screen.getByText("3/3 rows")).toBeInTheDocument();
    expect(resultCalls()).toBe(2);
  });

  it("shows the server message when cancel fails and reloads the run", async () => {
    const user = userEvent.setup();
    const finished = {...running, status: "completed", progress_done: 3} as Run;
    let runCalls = 0;
    mockedApi.mockImplementation((path: string, init?: RequestInit) => {
      if (path === "/api/metrics") return Promise.resolve([metric]) as never;
      if (path.includes("/results?")) return Promise.resolve(resultPage([])) as never;
      if (path.endsWith("/cancel")) return Promise.reject(new Error("Run is already finished")) as never;
      runCalls += 1;
      return Promise.resolve(runCalls === 1 && !init ? running : finished) as never;
    });
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await user.click(await screen.findByRole("button", {name: "Cancel"}));

    expect(await screen.findByText("Run is already finished")).toBeInTheDocument();
    expect(await screen.findByText("completed")).toBeInTheDocument();
    expect(screen.queryByRole("button", {name: "Cancel"})).not.toBeInTheDocument();
  });

  it("drops a stale page when its fetch fails and retries it", async () => {
    vi.useFakeTimers();
    let failNext = true;
    mockedApi.mockImplementation((path: string) => {
      if (path === "/api/metrics") return Promise.resolve([metric]) as never;
      if (path.includes("/results?")) {
        const offset = Number(new URLSearchParams(path.split("?")[1]).get("offset"));
        if (offset === 100 && failNext) {
          failNext = false;
          return Promise.reject(new Error("Results unavailable")) as never;
        }
        return Promise.resolve({...resultPage([result(offset, `row ${offset}`, 0.9)], 250), offset}) as never;
      }
      return Promise.resolve(run) as never;
    });
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);
    await act(async () => {});
    expect(screen.getByText("row 0")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", {name: "Next"}));
    await act(async () => {});
    expect(screen.getByText("Results unavailable")).toBeInTheDocument();
    expect(screen.queryByText("row 0")).not.toBeInTheDocument();

    await act(async () => {
      await vi.advanceTimersByTimeAsync(5000);
    });
    expect(screen.getByText("row 100")).toBeInTheDocument();
  });

  it("refreshes an open row drill-down when the run progresses", async () => {
    vi.useFakeTimers();
    const runs = [running, {...running, status: "completed", progress_done: 3} as Run];
    const row = {...result(0, "first", 0.9), details: {provider: {request_id: "req-1"}}};
    let cost = 0.0012;
    mockedApi.mockImplementation((path: string) => {
      if (path === "/api/metrics") return Promise.resolve([metric]) as never;
      if (path.includes("/results?")) return Promise.resolve(resultPage([row])) as never;
      if (path.endsWith(`/results/${row.id}`)) return Promise.resolve({...row, estimated_cost: cost}) as never;
      return Promise.resolve(runs.shift() ?? runs[0]) as never;
    });
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);
    await act(async () => {});
    fireEvent.click(screen.getByText("Result metadata"));
    await act(async () => {});
    expect(screen.getByText("$0.001200")).toBeInTheDocument();

    cost = 0.0034; // scoring finished server-side
    await act(async () => {
      await vi.advanceTimersByTimeAsync(2000);
    });
    expect(screen.getByText("$0.003400")).toBeInTheDocument();
  });

  it("pages through rows and asks the server for failures only", async () => {
    const user = userEvent.setup();
    mockedApi.mockImplementation((path: string) => {
      if (path === "/api/metrics") return Promise.resolve([metric]) as never;
      if (path.includes("/results?")) {
        const offset = Number(new URLSearchParams(path.split("?")[1]).get("offset"));
        return Promise.resolve({
          ...resultPage([result(offset, `row ${offset}`, 0.9)], 250),
          offset,
        }) as never;
      }
      return Promise.resolve(run) as never;
    });
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    expect(await screen.findByText("Rows 1–100 of 250")).toBeInTheDocument();
    expect(screen.getByRole("button", {name: "Previous"})).toBeDisabled();
    fireEvent.click(screen.getByRole("button", {name: "Next"}));
    expect(await screen.findByText("row 100")).toBeInTheDocument();
    expect(screen.getByText("Rows 101–200 of 250")).toBeInTheDocument();

    await user.click(screen.getByLabelText("Failures only"));
    await waitFor(() =>
      expect(mockedApi).toHaveBeenLastCalledWith(
        "/api/workspaces/workspace-1/runs/run-1/results?limit=100&offset=0&failures_only=true",
      ),
    );
  });
});

describe("RunReport honest summaries", () => {
  it("shows display names, median, counts, threshold and a one-decimal pass rate", async () => {
    const honest: Run = {
      ...run,
      summaries: [{...run.summaries[0], pass_rate: 6 / 7, p50: 0.75, scored_count: 7, errored_count: 93}],
    };
    mockReportApi(Promise.resolve([metric]), honest, [result(0, "first", 0.9)]);
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    expect(screen.getByText("Dataset answers")).toBeInTheDocument();
    expect(await screen.findByText("85.7% pass · passes at ≥ 0.5")).toBeInTheDocument();
    expect(screen.getByText("Median 0.750")).toBeInTheDocument();
    expect(screen.getByText("7 scored · 93 errored")).toBeInTheDocument();
    // Display names replace raw keys in cards, headers and sort options.
    expect(screen.queryByText(metric.key)).not.toBeInTheDocument();
    expect(screen.getByRole("columnheader", {name: "Faithfulness"})).toBeInTheDocument();
    expect(screen.getByRole("option", {name: "Faithfulness"})).toHaveValue(metric.key);
    // Rows are numbered from 1; static rows show processing time, not latency.
    expect(screen.getByRole("columnheader", {name: "Processing time"})).toBeInTheDocument();
    expect(within(screen.getAllByRole("row")[1]).getByText("1")).toBeInTheDocument();
  });

  it("keeps a metric that never scored and leaves it off the quality chart", async () => {
    const failed: Run = {
      ...run,
      summaries: [{
        ...run.summaries[0],
        mean: null,
        min: null,
        max: null,
        p50: null,
        pass_rate: null,
        scored_count: 0,
        errored_count: 4,
      }],
    };
    mockReportApi(Promise.resolve([metric]), failed);
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByText("RAG benchmark");
    expect(await screen.findByText("No pass rate: nothing scored")).toBeInTheDocument();
    expect(screen.getByText("0 scored · 4 errored")).toBeInTheDocument();
    const comparison = JSON.parse(
      screen.getAllByTestId("bar-chart")[0].getAttribute("data-points")!,
    );
    expect(comparison).toEqual([]);
  });

  it("colours only real passes green and leaves unjudged scores neutral", async () => {
    const unjudged = {
      ...result(1, "no threshold", null),
      scores: {[toxicity.key]: {score: 0.4, reason: null, passed: null, error: null}},
    };
    mockReportApi(Promise.resolve([toxicity]), {
      ...run,
      metric_config: {metrics: [{key: toxicity.key}]},
    }, [result(0, "passes", 0.1), result(2, "fails", 0.9), unjudged]);
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    expect(await screen.findByText("0.100")).toHaveClass("score", "good");
    expect(screen.getByText("0.900")).toHaveClass("score", "bad");
    const neutral = screen.getByText("0.400");
    expect(neutral).toHaveClass("score");
    expect(neutral).not.toHaveClass("good");
    expect(neutral).not.toHaveClass("bad");
  });

  it("clears the results error once a retry succeeds", async () => {
    vi.useFakeTimers();
    let failNext = true;
    mockedApi.mockImplementation((path: string) => {
      if (path === "/api/metrics") return Promise.resolve([metric]) as never;
      if (path.includes("/results?")) {
        if (failNext) {
          failNext = false;
          return Promise.reject(new Error("Results unavailable")) as never;
        }
        return Promise.resolve(resultPage([result(0, "row 0", 0.9)])) as never;
      }
      return Promise.resolve(run) as never;
    });
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);
    await act(async () => {});
    expect(screen.getByText("Results unavailable")).toBeInTheDocument();

    await act(async () => {
      await vi.advanceTimersByTimeAsync(5000);
    });
    expect(screen.getByText("row 0")).toBeInTheDocument();
    expect(screen.queryByText("Results unavailable")).not.toBeInTheDocument();
  });
});

describe("RunReport actions", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("names its download buttons and reports a failed download", async () => {
    vi.mocked(download).mockRejectedValueOnce(new Error("Download failed: Run not found"));
    mockReportApi(Promise.resolve([metric]));
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    fireEvent.click(await screen.findByRole("button", {name: "Download HTML report"}));
    expect(await screen.findByText("Download failed: Run not found")).toBeInTheDocument();
    expect(download).toHaveBeenCalledWith(
      "/api/workspaces/workspace-1/runs/run-1/report.html",
      "RAG benchmark.html",
    );
    expect(screen.getByRole("button", {name: "Download CSV results"})).toBeInTheDocument();
    expect(screen.getByRole("button", {name: "Download JSON results"})).toBeInTheDocument();
  });

  it("deletes a finished run after confirmation", async () => {
    const onDeleted = vi.fn();
    const confirm = vi.spyOn(window, "confirm").mockReturnValueOnce(false).mockReturnValueOnce(true);
    mockReportApi(Promise.resolve([metric]));
    render(<RunReport workspaceId="workspace-1" runId="run-1" onDeleted={onDeleted} />);

    const remove = await screen.findByRole("button", {name: "Delete"});
    fireEvent.click(remove);
    expect(confirm).toHaveBeenCalledOnce();
    expect(mockedApi).not.toHaveBeenCalledWith(
      "/api/workspaces/workspace-1/runs/run-1",
      {method: "DELETE"},
    );

    fireEvent.click(remove);
    await waitFor(() => expect(onDeleted).toHaveBeenCalledOnce());
    expect(mockedApi).toHaveBeenCalledWith(
      "/api/workspaces/workspace-1/runs/run-1",
      {method: "DELETE"},
    );
  });

  it("offers no delete while the run is running", async () => {
    mockReportApi(Promise.resolve([metric]), {...run, status: "running"});
    render(<RunReport workspaceId="workspace-1" runId="run-1" />);

    await screen.findByRole("button", {name: "Cancel"});
    expect(screen.queryByRole("button", {name: "Delete"})).not.toBeInTheDocument();
  });
});
