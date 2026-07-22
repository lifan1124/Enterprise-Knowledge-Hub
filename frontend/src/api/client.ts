const ACCESS_TOKEN_KEY = "enterprise_knowledge_hub_access_token";

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1"
).replace(/\/$/, "");

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly detail?: unknown,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export function getAccessToken(): string | null {
  return localStorage.getItem(ACCESS_TOKEN_KEY);
}

export function setAccessToken(accessToken: string): void {
  localStorage.setItem(ACCESS_TOKEN_KEY, accessToken);
}

export function clearAccessToken(): void {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
}

type ApiRequestOptions = Omit<RequestInit, "body" | "headers"> & {
  body?: unknown;
  headers?: HeadersInit;
};

export async function apiRequest<T>(
  path: string,
  options: ApiRequestOptions = {},
): Promise<T> {
  const { body, headers, ...requestOptions } = options;
  const requestHeaders = new Headers(headers);
  const accessToken = getAccessToken();

  if (accessToken) {
    requestHeaders.set("Authorization", `Bearer ${accessToken}`);
  }

  const hasJsonBody = body !== undefined && !(body instanceof FormData);
  if (hasJsonBody && !requestHeaders.has("Content-Type")) {
    requestHeaders.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE_URL}/${path.replace(/^\//, "")}`, {
    ...requestOptions,
    headers: requestHeaders,
    body:
      body === undefined
        ? undefined
        : hasJsonBody
          ? JSON.stringify(body)
          : (body as BodyInit),
  });

  if (response.status === 204) {
    return undefined as T;
  }

  const responseBody: unknown = await response.json().catch(() => undefined);

  if (!response.ok) {
    const detail = getErrorDetail(responseBody);
    throw new ApiError(detail ?? "Request failed", response.status, responseBody);
  }

  return responseBody as T;
}

function getErrorDetail(responseBody: unknown): string | undefined {
  if (
    typeof responseBody === "object" &&
    responseBody !== null &&
    "detail" in responseBody
  ) {
    const { detail } = responseBody as { detail?: unknown };
    return typeof detail === "string" ? detail : undefined;
  }

  return undefined;
}
