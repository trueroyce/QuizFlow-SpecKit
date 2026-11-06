// Polling with the rules from the plan: 1 second interval, 1/2/4/8 second backoff on failure,
// "unknown" once the last success is over 3 seconds old, and slow replies never overwrite newer ones.
import { useCallback, useEffect, useRef, useState } from "react";
import { ApiRequestError, request } from "../api/client";

export const POLL_INTERVAL_MS = 1000;
export const UNKNOWN_AFTER_MS = 3000;
export const BACKOFF_MS = [1000, 2000, 4000, 8000];

export interface SyncState<T> {
  data: T | null;
  connected: boolean;
  lastUpdated: Date | null;
  error: ApiRequestError | null;
  refresh: () => Promise<void>;
}

export function isStale(lastSuccessAt: number | null, now: number): boolean {
  return lastSuccessAt === null || now - lastSuccessAt > UNKNOWN_AFTER_MS;
}

export function nextDelay(failures: number): number {
  if (failures === 0) return POLL_INTERVAL_MS;
  return BACKOFF_MS[Math.min(failures - 1, BACKOFF_MS.length - 1)];
}

/** Keeps only the newest response. A reply to an older request is dropped. */
export class RequestSequence {
  private sent = 0;
  private applied = 0;

  begin(): number {
    this.sent += 1;
    return this.sent;
  }

  accept(id: number): boolean {
    if (id < this.applied) return false;
    this.applied = id;
    return true;
  }
}

export function usePolling<T>(path: string | null, intervalMs: number = POLL_INTERVAL_MS): SyncState<T> {
  const [data, setData] = useState<T | null>(null);
  const [connected, setConnected] = useState(true);
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);
  const [error, setError] = useState<ApiRequestError | null>(null);
  const sequence = useRef(new RequestSequence());
  const lastSuccess = useRef<number | null>(null);
  const failures = useRef(0);

  const refresh = useCallback(async () => {
    if (!path) return;
    const id = sequence.current.begin();
    try {
      const body = await request<T>(path);
      if (!sequence.current.accept(id)) return;
      lastSuccess.current = Date.now();
      failures.current = 0;
      setData(body);
      setLastUpdated(new Date());
      setConnected(true);
      setError(null);
    } catch (caught) {
      if (!sequence.current.accept(id)) return;
      failures.current += 1;
      setError(caught as ApiRequestError);
      setConnected(!isStale(lastSuccess.current, Date.now()));
    }
  }, [path]);

  useEffect(() => {
    if (!path) return;
    let timer: ReturnType<typeof setTimeout>;
    let stopped = false;
    const tick = async () => {
      await refresh();
      if (stopped) return;
      const delay = failures.current === 0 ? intervalMs : nextDelay(failures.current);
      timer = setTimeout(tick, delay);
    };
    void tick();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, [path, intervalMs, refresh]);

  return { data, connected, lastUpdated, error, refresh };
}
