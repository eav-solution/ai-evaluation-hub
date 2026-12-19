import {fireEvent, render, screen, waitFor} from "@testing-library/react";
import {beforeEach, describe, expect, it, vi} from "vitest";

import {SettingsPanel} from "@/components/SettingsPanel";
import {api} from "@/lib/api";

vi.mock("@/lib/api", () => ({api: vi.fn()}));

const mockedApi = vi.mocked(api);

function routeApi(overrides: {post?: () => Promise<unknown>} = {}) {
  mockedApi.mockImplementation((path: string, init?: RequestInit) => {
    if (path.endsWith("/provider-connections") && (!init || init.method === undefined)) {
      return Promise.resolve([
        {
          id: "c1",
          name: "OpenAI",
          connection_type: "openai",
          base_url: null,
          has_key: true,
          key_hint: "…1234",
        },
      ]) as never;
    }
    if (path.endsWith("/members")) {
      return Promise.resolve([]) as never;
    }
    if (init?.method === "POST" && overrides.post) {
      return overrides.post() as never;
    }
    return Promise.resolve({}) as never;
  });
}

describe("SettingsPanel connections", () => {
  beforeEach(() => {
    mockedApi.mockReset();
  });

  it("lists existing connections", async () => {
    routeApi();
    render(<SettingsPanel workspaceId="ws-1" />);
    await waitFor(() => expect(screen.getByText("OpenAI")).toBeDefined());
    expect(screen.getByText(/Provider connections/i)).toBeDefined();
  });

  it("reveals custom fields when the custom type is chosen", async () => {
    routeApi();
    render(<SettingsPanel workspaceId="ws-1" />);
    await waitFor(() => expect(screen.getByText("OpenAI")).toBeDefined());

    // native default: an API key field is shown
    expect(screen.getByPlaceholderText(/API key/i)).toBeDefined();

    fireEvent.change(screen.getByLabelText(/Connection type/i), {
      target: {value: "openai_compatible"},
    });
    expect(screen.getByPlaceholderText(/Base URL/i)).toBeDefined();
    expect(screen.getByPlaceholderText(/Connection name/i)).toBeDefined();
    expect(screen.getByText(/host\.docker\.internal/i)).toBeDefined();
  });

  it("drops a typed key when the connection type changes", async () => {
    routeApi();
    render(<SettingsPanel workspaceId="ws-1" />);
    await waitFor(() => expect(screen.getByText("OpenAI")).toBeDefined());

    fireEvent.change(screen.getByPlaceholderText(/API key/i), {target: {value: "sk-openai"}});
    fireEvent.change(screen.getByLabelText(/Connection type/i), {
      target: {value: "openai_compatible"},
    });
    fireEvent.change(screen.getByPlaceholderText(/Connection name/i), {target: {value: "Gateway"}});
    fireEvent.change(screen.getByPlaceholderText(/Base URL/i), {
      target: {value: "https://gateway.example/v1"},
    });
    fireEvent.click(screen.getByRole("button", {name: /Save connection/i}));

    await waitFor(() =>
      expect(mockedApi.mock.calls.some(([, init]) => init?.method === "POST")).toBe(true),
    );
    const post = mockedApi.mock.calls.find(([, init]) => init?.method === "POST");
    expect(JSON.parse(String(post?.[1]?.body)).api_key).toBeUndefined();
  });

  it("keeps entered values and shows the error when verification fails", async () => {
    routeApi({post: () => Promise.reject(new Error("The endpoint is not OpenAI-compatible"))});
    render(<SettingsPanel workspaceId="ws-1" />);
    await waitFor(() => expect(screen.getByText("OpenAI")).toBeDefined());

    fireEvent.change(screen.getByLabelText(/Connection type/i), {
      target: {value: "openai_compatible"},
    });
    fireEvent.change(screen.getByPlaceholderText(/Connection name/i), {
      target: {value: "My Gateway"},
    });
    fireEvent.change(screen.getByPlaceholderText(/Base URL/i), {
      target: {value: "http://localhost:11434/v1"},
    });
    fireEvent.click(screen.getByRole("button", {name: /Save connection/i}));

    await waitFor(() =>
      expect(screen.getByText(/not OpenAI-compatible/i)).toBeDefined(),
    );
    // entered values preserved
    expect((screen.getByPlaceholderText(/Base URL/i) as HTMLInputElement).value).toBe(
      "http://localhost:11434/v1",
    );
    expect((screen.getByPlaceholderText(/Connection name/i) as HTMLInputElement).value).toBe(
      "My Gateway",
    );
  });

  it("says Verifying only for connections that are verified", async () => {
    routeApi({post: () => new Promise(() => undefined)});
    render(<SettingsPanel workspaceId="ws-1" />);
    await waitFor(() => expect(screen.getByText("OpenAI")).toBeDefined());

    fireEvent.change(screen.getByLabelText("API key"), {target: {value: "sk-openai"}});
    fireEvent.click(screen.getByRole("button", {name: /Save connection/i}));
    expect(await screen.findByRole("button", {name: "Saving…"})).toBeDefined();
  });

  it("labels the custom connection fields and explains private addresses", async () => {
    routeApi({post: () => new Promise(() => undefined)});
    render(<SettingsPanel workspaceId="ws-1" />);
    await waitFor(() => expect(screen.getByText("OpenAI")).toBeDefined());

    fireEvent.change(screen.getByLabelText(/Connection type/i), {
      target: {value: "openai_compatible"},
    });
    fireEvent.change(screen.getByLabelText("Connection name"), {target: {value: "Local"}});
    fireEvent.change(screen.getByLabelText("Base URL"), {target: {value: "https://g.example/v1"}});
    expect(screen.getByLabelText("API key (optional)")).toBeDefined();
    expect(screen.getByLabelText("Base URL")).toHaveAccessibleDescription(/ALLOW_PRIVATE_ENDPOINTS=true/);
    fireEvent.click(screen.getByRole("button", {name: /Save connection/i}));
    expect(await screen.findByRole("button", {name: "Verifying…"})).toBeDefined();
  });

  it("shows why removing a connection failed", async () => {
    routeApi();
    const route = mockedApi.getMockImplementation()!;
    mockedApi.mockImplementation((path: string, init?: RequestInit) =>
      init?.method === "DELETE" ? Promise.reject(new Error("Connection is in use")) : route(path, init),
    );
    render(<SettingsPanel workspaceId="ws-1" />);

    fireEvent.click(await screen.findByRole("button", {name: "Remove OpenAI"}));
    expect(await screen.findByText("Connection is in use")).toBeDefined();
  });
});
