import {render, screen, waitFor, within} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {beforeEach, describe, expect, it, vi} from "vitest";

import DatasetsPage from "@/app/w/[workspace]/datasets/page";
import {api} from "@/lib/api";

vi.mock("next/navigation", () => ({
  useParams: () => ({workspace: "workspace-1"}),
}));

vi.mock("@/lib/api", () => ({api: vi.fn()}));

const mockedApi = vi.mocked(api);

describe("DatasetsPage", () => {
  beforeEach(() => {
    mockedApi.mockImplementation(async (path: string) => {
      if (path === "/api/metrics") {
        return [
          {
            key: "deepeval.contextual_relevancy",
            category: "rag",
            sample_kind: "single_turn",
            requires: ["retrieval_contexts"],
          },
          {
            key: "deepeval.bias",
            category: "general",
            sample_kind: "single_turn",
            requires: [],
          },
          {
            key: "deepeval.answer_relevancy",
            category: "rag",
            sample_kind: "single_turn",
            requires: [],
          },
          {
            key: "deepeval.agent_loop_detection",
            category: "agentic",
            sample_kind: "agent_trace",
            requires: ["agent_trace"],
          },
          {
            key: "deepeval.tool_correctness",
            category: "agentic",
            sample_kind: "agent_trace",
            requires: ["tools_called", "expected_tools"],
          },
          {
            key: "deepeval.conversation_completeness",
            category: "general",
            sample_kind: "conversation",
            requires: ["turns"],
          },
          {
            key: "deepeval.role_adherence",
            category: "general",
            sample_kind: "conversation",
            requires: ["turns", "chatbot_role"],
          },
          {
            key: "deepeval.mcp_task_completion",
            category: "agentic",
            sample_kind: "conversation",
            requires: ["turns", "mcp_metadata"],
          },
          {
            key: "deepeval.image_coherence",
            category: "general",
            sample_kind: "multimodal",
            requires: ["input", "actual_output"],
          },
          {
            key: "deepeval.image_helpfulness",
            category: "general",
            sample_kind: "multimodal",
            requires: ["input", "actual_output"],
          },
        ] as never;
      }
      if (path === "/api/workspaces/workspace-1/datasets") {
        return [
          {
            id: "rag-data",
            name: "RAG examples",
            format: "jsonl",
            row_count: 5,
            storage_path: "hidden",
            schema_map: {input: "question", contexts: "documents"},
          },
          {
            id: "general-data",
            name: "General outputs",
            format: "csv",
            row_count: 3,
            storage_path: "hidden",
            schema_map: {input: "prompt", actual_output: "answer"},
          },
          {
            id: "agent-data",
            name: "Agent traces",
            format: "jsonl",
            row_count: 2,
            storage_path: "hidden",
            schema_map: {
              input: "prompt",
              actual_output: "answer",
              agent_trace: "trace",
              tools_called: "called",
              expected_tools: "expected",
            },
          },
          {
            id: "conversation-data",
            name: "Support chats",
            format: "jsonl",
            row_count: 4,
            storage_path: "hidden",
            schema_map: {turns: "history"},
          },
          {
            id: "mcp-data",
            name: "MCP chats",
            format: "jsonl",
            row_count: 2,
            storage_path: "hidden",
            schema_map: {turns: "history", mcp_metadata: "servers"},
          },
        ] as never;
      }
      return undefined as never;
    });
  });

  it("filters upgraded rows by inferred capability without losing datasets", async () => {
    const user = userEvent.setup();
    render(<DatasetsPage />);

    expect(await screen.findByText("RAG examples")).toBeInTheDocument();
    expect(screen.getByText("General outputs")).toBeInTheDocument();
    expect(screen.getByText("Agent traces")).toBeInTheDocument();
    expect(screen.getByText("Support chats")).toBeInTheDocument();
    expect(screen.getByText("MCP chats")).toBeInTheDocument();
    const ragRow = screen.getByText("RAG examples").closest(".dataset-row");
    const generalRow = screen.getByText("General outputs").closest(".dataset-row");
    expect(ragRow).not.toBeNull();
    expect(generalRow).not.toBeNull();
    expect(within(ragRow as HTMLElement).getByText("RAG")).toBeInTheDocument();
    expect(within(ragRow as HTMLElement).getByText("3 compatible metrics")).toBeInTheDocument();
    expect(within(generalRow as HTMLElement).getByText("General")).toBeInTheDocument();
    expect(within(generalRow as HTMLElement).getByText("4 compatible metrics")).toBeInTheDocument();
    const agentRow = screen.getByText("Agent traces").closest(".dataset-row");
    expect(agentRow).not.toBeNull();
    expect(within(agentRow as HTMLElement).getByText("Agentic")).toBeInTheDocument();
    expect(within(agentRow as HTMLElement).getByText("General")).toBeInTheDocument();
    expect(within(agentRow as HTMLElement).getByText("6 compatible metrics")).toBeInTheDocument();
    const conversationRow = screen.getByText("Support chats").closest(".dataset-row");
    const mcpRow = screen.getByText("MCP chats").closest(".dataset-row");
    expect(
      within(conversationRow as HTMLElement).getByText("General"),
    ).toBeInTheDocument();
    expect(
      within(conversationRow as HTMLElement).getByText("3 compatible metrics"),
    ).toBeInTheDocument();
    expect(within(mcpRow as HTMLElement).getByText("General")).toBeInTheDocument();
    expect(within(mcpRow as HTMLElement).getByText("Agentic")).toBeInTheDocument();
    expect(
      within(mcpRow as HTMLElement).getByText("4 compatible metrics"),
    ).toBeInTheDocument();

    await user.click(screen.getByRole("button", {name: "RAG"}));
    expect(screen.getByText("RAG examples")).toBeInTheDocument();
    expect(screen.queryByText("General outputs")).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", {name: "General"}));
    expect(screen.queryByText("RAG examples")).not.toBeInTheDocument();
    expect(screen.getByText("General outputs")).toBeInTheDocument();
    expect(screen.getByText("Support chats")).toBeInTheDocument();

    await user.click(screen.getByRole("button", {name: "Agentic"}));
    expect(screen.getByText("Agent traces")).toBeInTheDocument();
    expect(screen.getByText("MCP chats")).toBeInTheDocument();
    expect(screen.queryByText("General outputs")).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", {name: "All"}));
    await waitFor(() => {
      expect(screen.getByText("RAG examples")).toBeInTheDocument();
      expect(screen.getByText("General outputs")).toBeInTheDocument();
    });
  });

  it("asks before deleting and shows the server's refusal", async () => {
    const user = userEvent.setup();
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(false);
    render(<DatasetsPage />);
    const row = (await screen.findByText("RAG examples")).closest(".dataset-row") as HTMLElement;

    await user.click(within(row).getByRole("button", {name: "Delete RAG examples"}));
    expect(confirm).toHaveBeenCalledWith('Delete dataset "RAG examples"?');
    expect(mockedApi.mock.calls.some(([, init]) => init?.method === "DELETE")).toBe(false);

    confirm.mockReturnValue(true);
    const listing = mockedApi.getMockImplementation()!;
    mockedApi.mockImplementation(async (path: string, init?: RequestInit) => {
      if (init?.method === "DELETE") {
        throw new Error("Dataset is used by 1 run. Delete it on the Runs page first.");
      }
      return listing(path, init);
    });
    await user.click(within(row).getByRole("button", {name: "Delete RAG examples"}));

    expect(
      await screen.findByText("Dataset is used by 1 run. Delete it on the Runs page first."),
    ).toBeInTheDocument();
    expect(screen.getByText("RAG examples")).toBeInTheDocument();
    confirm.mockRestore();
  });

  it("maps columns of a saved dataset", async () => {
    const user = userEvent.setup();
    const listing = mockedApi.getMockImplementation()!;
    mockedApi.mockImplementation(async (path: string, init?: RequestInit) => {
      if (path === "/api/workspaces/workspace-1/datasets/general-data" && !init) {
        return {
          id: "general-data",
          name: "General outputs",
          format: "csv",
          row_count: 3,
          storage_path: "hidden",
          schema_map: {input: "prompt"},
          preview: [{prompt: "q", response: "a"}],
        } as never;
      }
      if (init?.method === "PATCH") return {} as never;
      return listing(path, init);
    });
    render(<DatasetsPage />);
    const row = (await screen.findByText("General outputs")).closest(".dataset-row") as HTMLElement;

    await user.click(within(row).getByRole("button", {name: "Map columns"}));
    await user.selectOptions(await screen.findByLabelText("Actual output"), "response");
    await user.click(screen.getByRole("button", {name: "Save mapping"}));

    await waitFor(() => expect(screen.queryByText("Common / RAG")).not.toBeInTheDocument());
    const patch = mockedApi.mock.calls.find(([, init]) => init?.method === "PATCH");
    expect(patch?.[0]).toBe("/api/workspaces/workspace-1/datasets/general-data/schema-map");
    expect(JSON.parse(String(patch?.[1]?.body))).toEqual({
      schema_map: {input: "prompt", actual_output: "response"},
    });
  });
});
