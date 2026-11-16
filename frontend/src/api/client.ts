// Same-origin API client. State changes carry the CSRF header required by the backend.

export class ApiRequestError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    readonly retryable: boolean,
    readonly correlationId: string | null,
    readonly details?: Record<string, unknown>,
  ) {
    super(message);
    this.name = "ApiRequestError";
  }
}

export interface RequestOptions {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  json?: unknown;
  body?: FormData;
}

const UNSAFE = new Set(["POST", "PUT", "PATCH", "DELETE"]);

export async function request<T = unknown>(path: string, options: RequestOptions = {}): Promise<T> {
  const method = options.method ?? "GET";
  const headers: Record<string, string> = {};
  if (UNSAFE.has(method)) headers["X-QuizFlow-CSRF"] = "1";
  if (options.json !== undefined) headers["Content-Type"] = "application/json";

  let response: Response;
  try {
    response = await fetch(path, {
      method,
      headers,
      credentials: "same-origin",
      body: options.json !== undefined ? JSON.stringify(options.json) : options.body,
    });
  } catch {
    // The request may or may not have reached the server, so callers must re-check state.
    throw new ApiRequestError(0, "NETWORK_UNKNOWN", "連線中斷，結果未知，請重新查詢狀態。", true, null);
  }

  if (response.status === 204) return undefined as T;
  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    const error = payload?.error;
    throw new ApiRequestError(
      response.status,
      error?.code ?? "TEMPORARILY_UNAVAILABLE",
      error?.message ?? "服務暫時無法使用，結果尚未確認，請重新查詢狀態。",
      error?.retryable ?? true,
      error?.correlationId ?? null,
      error?.details,
    );
  }
  return payload as T;
}
