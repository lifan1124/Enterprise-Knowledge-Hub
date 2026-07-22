import { beforeEach, describe, expect, it, vi } from "vitest";

import { ApiError, apiRequest, clearAccessToken, setAccessToken } from "./client";

const values = new Map<string, string>();

Object.defineProperty(globalThis, "localStorage", {
  value: {
    getItem: (key: string) => values.get(key) ?? null,
    setItem: (key: string, value: string) => values.set(key, value),
    removeItem: (key: string) => values.delete(key),
  },
});

describe("apiRequest", () => {
  beforeEach(() => { values.clear(); vi.restoreAllMocks(); });

  it("adds the saved JWT to a JSON request", async () => {
    setAccessToken("test-token");
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify({ ok: true }), { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    await apiRequest<{ ok: boolean }>("/health", { method: "POST", body: { value: 1 } });
    const [, options] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(new Headers(options.headers).get("Authorization")).toBe("Bearer test-token");
    expect(new Headers(options.headers).get("Content-Type")).toBe("application/json");
    expect(options.body).toBe('{"value":1}');
  });

  it("throws ApiError with the backend detail", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({ detail: "No permission" }), { status: 403 })));
    await expect(apiRequest("/admin")).rejects.toMatchObject({ message: "No permission", status: 403 });
    clearAccessToken();
  });
});
