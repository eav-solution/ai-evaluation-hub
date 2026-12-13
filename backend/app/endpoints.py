import ipaddress
import json
import re
import socket
import time
import urllib.request
from typing import Any, Literal
from urllib.parse import ParseResult, urlparse

import httpcore
import httpx
from jsonpath_ng.ext import parse
from pydantic import BaseModel, Field, field_validator, model_validator

from app.config import settings
from app.evals.base import EvalRow
from app.evals.samples import (
    ConversationSample,
    conversation_actual_preview,
    conversation_input_preview,
)
from app.security import decrypt_secret


_STRUCTURED_RESPONSE_FIELDS = {
    "agent_trace",
    "tools_called",
    "expected_tools",
    "turns",
    "mcp_events",
}


_PLACEHOLDER = re.compile(r"\{\{\w+\}\}")


def render_template(template, row: EvalRow):
    if isinstance(row, ConversationSample):
        values = {
            # Per-turn data appears only where a turn carries it, so endpoints
            # written for the plain {role, content, metadata} shape keep working.
            "{{turns}}": [
                {
                    key: value
                    for key, value in turn.model_dump(mode="json").items()
                    if key not in ("retrieval_context", "tools_called") or value
                }
                for turn in row.turns
            ],
            "{{chatbot_role}}": row.chatbot_role or "",
            "{{input}}": conversation_input_preview(row),
            "{{actual_output}}": conversation_actual_preview(row),
        }
    else:
        values = {
            "{{input}}": row.input,
            "{{contexts}}": row.contexts or [],
            "{{context}}": row.context or [],
            "{{retrieval_contexts}}": row.retrieval_contexts or [],
            "{{expected_output}}": row.expected_output,
            "{{actual_output}}": row.actual_output,
        }
    if isinstance(template, dict):
        return {key: render_template(value, row) for key, value in template.items()}
    if isinstance(template, list):
        return [render_template(value, row) for value in template]
    if not isinstance(template, str):
        return template
    if template in values:
        return values[template]

    # One pass over the original template, so placeholder text inside inserted
    # dataset values (e.g. an input containing "{{expected_output}}") stays literal.
    def replace(match: re.Match) -> str:
        if match.group(0) not in values:
            return match.group(0)
        value = values[match.group(0)]
        return json.dumps(value) if isinstance(value, (dict, list)) else str(value or "")

    return _PLACEHOLDER.sub(replace, template)


def extract_answer(payload, expression: str) -> str:
    matches = parse(expression).find(payload)
    if not matches:
        raise ValueError("Response JSONPath matched no values")
    value = matches[0].value
    return value if isinstance(value, str) else json.dumps(value)


def _resolved_response_mappings(config: dict) -> dict[str, str]:
    mappings = dict(config.get("response_mappings") or {})
    legacy = config.get("response_jsonpath")
    if legacy and "actual_output" not in mappings:
        mappings["actual_output"] = legacy
    return mappings


def extract_response_fields(payload, config: dict) -> dict[str, Any]:
    values: dict[str, Any] = {}
    for field, expression in _resolved_response_mappings(config).items():
        matches = parse(expression).find(payload)
        if not matches:
            raise ValueError(f"Response JSONPath for {field} matched no values")
        if field == "actual_output":
            answer = matches[0].value
            values[field] = answer if isinstance(answer, str) else json.dumps(answer)
            continue
        if field in _STRUCTURED_RESPONSE_FIELDS:
            if len(matches) > 1:
                values[field] = [match.value for match in matches]
            else:
                single = matches[0].value
                values[field] = single if isinstance(single, (list, str)) else [single]
            continue
        if len(matches) > 1:
            values[field] = [match.value for match in matches]
        else:
            # A directly matched list is already the context list; anything else is one item.
            single = matches[0].value
            values[field] = single if isinstance(single, list) else [single]
    return values


def validate_url(url: str) -> ParseResult:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Endpoint URL must use HTTP or HTTPS")
    if parsed.username or parsed.password:
        raise ValueError("Endpoint URL must not contain credentials")
    return parsed


def _validate_destination(
    parsed: ParseResult,
    *,
    allow_private: bool | None = None,
) -> tuple[str, ...]:
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    addresses = socket.getaddrinfo(
        parsed.hostname,
        port,
        type=socket.SOCK_STREAM,
    )
    if not addresses:
        raise ValueError("Endpoint hostname did not resolve")
    resolved_addresses = tuple(dict.fromkeys(address[4][0] for address in addresses))
    if allow_private is None:
        allow_private = settings.allow_private_endpoints
    if allow_private:
        return resolved_addresses
    for address in resolved_addresses:
        resolved = ipaddress.ip_address(address)
        if not resolved.is_global:
            raise ValueError("Endpoint resolves to a private or non-public address")
    return resolved_addresses


def _pinned_host(hostname: str) -> str:
    return hostname.encode("idna").decode("ascii").lower()


class PinnedSyncBackend(httpcore.SyncBackend):
    """Connects `hostname` to the address that was validated, so DNS cannot
    answer differently between the check and the request. TLS and the Host
    header still use the hostname."""

    def __init__(self, hostname: str, ip_address: str):
        self._hostname = _pinned_host(hostname)
        self._ip_address = ip_address

    def connect_tcp(self, host, port, timeout=None, local_address=None, socket_options=None):
        connect_host = self._ip_address if host.lower() == self._hostname else host
        return super().connect_tcp(
            connect_host,
            port,
            timeout=timeout,
            local_address=local_address,
            socket_options=socket_options,
        )


class PinnedAsyncBackend(httpcore.AnyIOBackend):
    def __init__(self, hostname: str, ip_address: str):
        self._hostname = _pinned_host(hostname)
        self._ip_address = ip_address

    async def connect_tcp(self, host, port, timeout=None, local_address=None, socket_options=None):
        connect_host = self._ip_address if host.lower() == self._hostname else host
        return await super().connect_tcp(
            connect_host,
            port,
            timeout=timeout,
            local_address=local_address,
            socket_options=socket_options,
        )


def pinned_transport(hostname: str, ip_address: str, *, async_: bool = False, backend=None):
    if async_:
        transport = httpx.AsyncHTTPTransport(trust_env=False)
        backend = backend or PinnedAsyncBackend(hostname, ip_address)
    else:
        transport = httpx.HTTPTransport(trust_env=False)
        backend = backend or PinnedSyncBackend(hostname, ip_address)
    transport._pool._network_backend = backend  # type: ignore[attr-defined]
    return transport


def _proxy_configured(scheme: str) -> bool:
    return bool(urllib.request.getproxies().get(scheme))


def safe_transport(url: str, *, async_: bool = False):
    """Check where `url` resolves (private addresses need
    ALLOW_PRIVATE_ENDPOINTS) and return a transport pinned to that address.
    Behind a configured proxy the proxy connects, so nothing is pinned."""
    parsed = validate_url(url)
    try:
        addresses = _validate_destination(parsed)
    except OSError as exc:
        raise ValueError(f"Could not resolve {parsed.hostname}") from exc
    if _proxy_configured(parsed.scheme):
        return None
    return pinned_transport(parsed.hostname, addresses[0], async_=async_)


def _request(method: str, url: str, headers: dict[str, str], body) -> httpx.Response:
    """One request with a total deadline (resolution and transfer) and a cap on
    the decoded body size. The deadline is checked after each chunk and every
    network wait is capped by the time left at the start, so a slow-dripping
    server is cut off within about twice the deadline at worst. Parsing is
    bounded by the size cap."""
    deadline = time.monotonic() + settings.endpoint_timeout_seconds

    def remaining() -> float:
        left = deadline - time.monotonic()
        if left <= 0:
            raise httpx.TimeoutException(
                f"Endpoint did not respond within {settings.endpoint_timeout_seconds:g} seconds"
            )
        return left

    transport = safe_transport(url)
    with httpx.Client(transport=transport, follow_redirects=False) as client:
        with client.stream(
            method, url, headers=headers, json=body, timeout=remaining()
        ) as response:
            content = bytearray()
            for chunk in response.iter_bytes():
                content += chunk
                if len(content) > settings.endpoint_max_response_bytes:
                    raise ValueError(
                        "Endpoint response exceeds "
                        f"{settings.endpoint_max_response_bytes} bytes"
                    )
                remaining()
    # Decoded already, so no content-encoding header goes with it.
    return httpx.Response(
        response.status_code, content=bytes(content), request=response.request
    )


def _retryable(exc: httpx.HTTPError) -> bool:
    """Network errors and 408, 429 and 5xx answers may pass; other 4xx will not."""
    if not isinstance(exc, httpx.HTTPStatusError):
        return True
    status = exc.response.status_code
    return status in (408, 429) or status >= 500


_URL = re.compile(r"https?://[^\s'\"<>]+")


def redact_urls(text: str) -> str:
    """Drop credentials, query and fragment from every URL in `text`."""

    def clean(match: re.Match) -> str:
        parsed = urlparse(match.group(0))
        host = parsed.netloc.rpartition("@")[2]
        return f"{parsed.scheme}://{host}{parsed.path}"

    return _URL.sub(clean, text)


def call_endpoint(
    config: dict,
    row: EvalRow,
    *,
    encrypted_headers: bool = True,
    retries: int | None = None,
) -> tuple[str, object, float]:
    method = config.get("method", "POST").upper()
    if method not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
        raise ValueError("Unsupported endpoint method")

    headers = {
        key: decrypt_secret(value) if encrypted_headers else value
        for key, value in config.get("headers", {}).items()
    }
    body = render_template(config.get("body_template"), row)
    url = config["url"]
    max_retries = settings.endpoint_retries if retries is None else retries

    for attempt in range(max_retries + 1):
        started = time.perf_counter()
        try:
            response = _request(method, url, headers, body)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            if attempt >= max_retries or not _retryable(exc):
                raise
            time.sleep(2**attempt)
            continue

        latency_ms = (time.perf_counter() - started) * 1000
        payload = response.json()
        answer = extract_response_fields(payload, config)["actual_output"]
        return answer, payload, latency_ms

    raise RuntimeError("Endpoint retry loop exhausted")


class EndpointConfig(BaseModel):
    url: str
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"] = "POST"
    headers: dict[str, str] = Field(default_factory=dict)
    body_template: Any = None
    response_jsonpath: str | None = Field(default=None, min_length=1)
    response_mappings: dict[str, str] = Field(default_factory=dict)

    @field_validator("url")
    @classmethod
    def _valid_url(cls, value: str) -> str:
        validate_url(value)
        return value

    @field_validator("response_jsonpath")
    @classmethod
    def _valid_jsonpath(cls, value: str | None) -> str | None:
        if value is None:
            return value
        try:
            parse(value)
        except Exception as exc:
            raise ValueError("Invalid response JSONPath") from exc
        return value

    @field_validator("response_mappings")
    @classmethod
    def _valid_response_mappings(cls, value: dict[str, str]) -> dict[str, str]:
        allowed = {
            "actual_output",
            "context",
            "retrieval_contexts",
            "agent_trace",
            "tools_called",
            "expected_tools",
            "turns",
            "mcp_events",
        }
        unknown = set(value) - allowed
        if unknown:
            raise ValueError(f"Unknown response mapping: {sorted(unknown)[0]}")
        for field, expression in value.items():
            if not expression:
                raise ValueError(f"Response mapping for {field} must not be empty")
            try:
                parse(expression)
            except Exception as exc:
                raise ValueError(f"Invalid response JSONPath for {field}") from exc
        return value

    @model_validator(mode="after")
    def _actual_output_mapping(self):
        named = self.response_mappings.get("actual_output")
        if self.response_jsonpath and named and self.response_jsonpath != named:
            raise ValueError("Legacy and named actual_output mappings conflict")
        if not self.response_jsonpath and not named:
            raise ValueError("Endpoint response needs an actual_output mapping")
        return self

    def resolved_response_mappings(self) -> dict[str, str]:
        return _resolved_response_mappings(self.model_dump())
