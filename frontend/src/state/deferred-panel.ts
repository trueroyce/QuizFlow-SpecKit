
import { useEffect, useState } from "react";
import { ApiRequestError, request } from "../api/client";

// Opening a panel or updating the same round invalidates the previous request and its cached view.
export function useDeferredPanel<T>(path: string, revision: number) {
  const [open, setOpen] = useState(false);
  const [value, setValue] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!open) return;
    let current = true;
    setValue(null);
    setError(null);
    request<T>(path)
      .then((next) => { if (current) setValue(next); })
      .catch((caught: ApiRequestError) => { if (current) setError(caught.message); });
    return () => { current = false; };
  }, [open, path, revision]);

  return { value: open ? value : null, error: open ? error : null, setOpen };
}
