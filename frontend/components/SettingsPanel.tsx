"use client";

import {FormEvent, useEffect, useState} from "react";

import {AppearancePanel} from "@/components/AppearancePanel";
import {api} from "@/lib/api";
import type {ConnectionType, ProviderConnection} from "@/lib/types";

type Member = {email: string; role: string};

const TYPE_LABELS: Record<ConnectionType, string> = {
  openai: "OpenAI",
  anthropic: "Anthropic",
  openai_compatible: "OpenAI-compatible",
};

export function SettingsPanel({workspaceId}: {workspaceId: string}) {
  const [connections, setConnections] = useState<ProviderConnection[]>([]);
  const [members, setMembers] = useState<Member[]>([]);
  const [error, setError] = useState("");

  const [connectionType, setConnectionType] = useState<ConnectionType>("openai");
  const [name, setName] = useState("");
  const [baseUrl, setBaseUrl] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [busy, setBusy] = useState(false);
  const [formError, setFormError] = useState("");

  const isCustom = connectionType === "openai_compatible";

  async function refresh() {
    try {
      const [nextConnections, nextMembers] = await Promise.all([
        api<ProviderConnection[]>(`/api/workspaces/${workspaceId}/provider-connections`),
        api<Member[]>(`/api/workspaces/${workspaceId}/members`),
      ]);
      setConnections(nextConnections);
      setMembers(nextMembers);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not load settings");
    }
  }

  useEffect(() => {
    refresh();
  }, [workspaceId]);

  async function saveConnection(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setFormError("");
    try {
      const body = isCustom
        ? {
            connection_type: connectionType,
            name,
            base_url: baseUrl,
            api_key: apiKey || undefined,
          }
        : {connection_type: connectionType, api_key: apiKey};
      await api(`/api/workspaces/${workspaceId}/provider-connections`, {
        method: "POST",
        body: JSON.stringify(body),
      });
      setName("");
      setBaseUrl("");
      setApiKey("");
      refresh();
    } catch (reason) {
      setFormError(reason instanceof Error ? reason.message : "Could not save connection");
    } finally {
      setBusy(false);
    }
  }

  async function addMember(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    // currentTarget is cleared once the handler awaits, so keep the form.
    const formElement = event.currentTarget;
    const form = new FormData(formElement);
    setError("");
    try {
      await api(`/api/workspaces/${workspaceId}/members`, {
        method: "POST",
        body: JSON.stringify({email: form.get("email"), role: form.get("role")}),
      });
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not add member");
      return;
    }
    formElement.reset();
    refresh();
  }

  return (
    <div className="settings-grid">
      {error && <p className="notice error">{error}</p>}
      <section className="panel">
        <p className="step">Judge &amp; generator providers</p>
        <h2>Provider connections</h2>
        <p className="muted">Keys are encrypted before they reach persistent storage.</p>
        <div className="item-list">
          {connections.map((connection) => (
            <div className="list-row" key={connection.id}>
              <span>
                <strong>{connection.name}</strong>
                <small>
                  {TYPE_LABELS[connection.connection_type]}
                  {connection.base_url ? ` · ${connection.base_url}` : ""}
                  {connection.has_key ? ` · key ${connection.key_hint}` : " · no key"}
                </small>
              </span>
              <button
                className="ghost"
                aria-label={`Remove ${connection.name}`}
                onClick={async () => {
                  setError("");
                  try {
                    await api(
                      `/api/workspaces/${workspaceId}/provider-connections/${connection.id}`,
                      {method: "DELETE"},
                    );
                  } catch (reason) {
                    setError(reason instanceof Error ? reason.message : "Could not remove the connection");
                  }
                  refresh();
                }}
              >
                Remove
              </button>
            </div>
          ))}
          {!connections.length && <p className="empty">No connections yet.</p>}
        </div>

        <form className="stack" onSubmit={saveConnection}>
          <label>
            Connection type
            <select
              value={connectionType}
              onChange={(event) => {
                // A key typed for one provider must not be sent to another.
                setApiKey("");
                setConnectionType(event.target.value as ConnectionType);
              }}
            >
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
              <option value="openai_compatible">OpenAI-compatible</option>
            </select>
          </label>
          {isCustom && (
            <>
              <label>
                Connection name
                <input
                  placeholder="Connection name"
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                  required
                />
              </label>
              <label>
                Base URL
                <input
                  placeholder="Base URL (e.g. https://gateway.example.com/v1)"
                  value={baseUrl}
                  onChange={(event) => setBaseUrl(event.target.value)}
                  required
                  aria-describedby="base-url-hint"
                />
              </label>
              <p className="muted" id="base-url-hint">
                Local and private addresses (<code>localhost</code>, LAN IPs, and from a Docker
                deployment <code>http://host.docker.internal:11434/v1</code> for a service on the
                host) work only when the server sets <code>ALLOW_PRIVATE_ENDPOINTS=true</code>.
              </p>
              <label>
                API key (optional)
                <input
                  type="password"
                  placeholder="API key (optional)"
                  value={apiKey}
                  onChange={(event) => setApiKey(event.target.value)}
                />
              </label>
            </>
          )}
          {!isCustom && (
            <label>
              API key
              <input
                type="password"
                placeholder="API key"
                value={apiKey}
                onChange={(event) => setApiKey(event.target.value)}
                required
                minLength={4}
              />
            </label>
          )}
          {formError && <p className="notice error">{formError}</p>}
          <button className="primary" disabled={busy}>
            {/* Only OpenAI-compatible connections are checked before saving. */}
            {busy ? (isCustom ? "Verifying…" : "Saving…") : "Save connection"}
          </button>
        </form>
      </section>

      <section className="panel">
        <p className="step">Workspace access</p>
        <h2>Members</h2>
        <div className="item-list">
          {members.map((member) => (
            <div className="list-row" key={member.email}>
              <span><strong>{member.email}</strong><small>{member.role}</small></span>
            </div>
          ))}
        </div>
        <form className="inline-form" onSubmit={addMember}>
          <input
            name="email"
            type="email"
            placeholder="Existing user email"
            aria-label="Email of an existing user"
            required
          />
          <select name="role" aria-label="Role">
            <option value="member">Member</option>
            <option value="owner">Owner</option>
          </select>
          <button className="primary">Add member</button>
        </form>
      </section>

      <AppearancePanel />
    </div>
  );
}
