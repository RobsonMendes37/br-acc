/**
 * @file useServerPaginatedList.ts
 * @description Hooks reutilizáveis para busca com debounce, cache LRU limitado por página,
 * cancelamento via AbortController, keepPreviousData e prefetch silencioso da próxima página.
 */
import { useCallback, useEffect, useMemo, useRef, useState } from "react";

/** Atrasa a propagação de um valor (300ms padrão), zerando imediatamente strings vazias. */
export function useDebouncedValue<T>(value: T, delayMs = 300): T {
  const [debounced, setDebounced] = useState<T>(value);

  useEffect(() => {
    if (typeof value === "string" && value.length === 0) {
      setDebounced(value);
      return;
    }
    const timer = window.setTimeout(() => setDebounced(value), delayMs);
    return () => window.clearTimeout(timer);
  }, [value, delayMs]);

  return debounced;
}

export interface ServerPaginatedOptions<
  TParams extends { page: number },
  TResponse extends { page?: number; total_pages?: number },
> {
  params: TParams;
  fetcher: (params: TParams, signal: AbortSignal) => Promise<TResponse>;
  errorFallback: string;
  maxCacheEntries?: number;
  enabled?: boolean;
}

export interface ServerPaginatedResult<TResponse> {
  data: TResponse | null;
  loading: boolean;
  error: string | null;
  refresh: () => void;
}

function setLruCache<T>(
  cache: Map<string, T>,
  key: string,
  value: T,
  maxEntries: number,
): void {
  if (cache.has(key)) {
    cache.delete(key);
  } else {
    while (cache.size >= maxEntries) {
      const oldestKey = cache.keys().next().value;
      if (oldestKey === undefined) break;
      cache.delete(oldestKey);
    }
  }
  cache.set(key, value);
}

/**
 * Gerencia consultas paginadas server-side com cache LRU em memória,
 * preservação dos dados anteriores durante transição (`keepPreviousData`) e prefetch N+1.
 */
export function useServerPaginatedList<
  TParams extends { page: number },
  TResponse extends { page?: number; total_pages?: number },
>({
  params,
  fetcher,
  errorFallback,
  maxCacheEntries = 40,
  enabled = true,
}: ServerPaginatedOptions<TParams, TResponse>): ServerPaginatedResult<TResponse> {
  const [data, setData] = useState<TResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reloadTick, setReloadTick] = useState(0);

  const cacheRef = useRef<Map<string, TResponse>>(new Map());
  const fetcherRef = useRef(fetcher);
  fetcherRef.current = fetcher;

  const paramsKey = JSON.stringify(params);
  const stableParams = useMemo(() => JSON.parse(paramsKey) as TParams, [paramsKey]);

  const refresh = useCallback(() => {
    cacheRef.current.clear();
    setReloadTick((tick) => tick + 1);
  }, []);

  useEffect(() => {
    if (!enabled) return;

    const controller = new AbortController();
    const cache = cacheRef.current;

    const prefetchNext = (curPage: number, maxPages: number) => {
      if (curPage >= maxPages) return;
      const nextParams = { ...stableParams, page: curPage + 1 };
      const nextKey = JSON.stringify(nextParams);
      if (cache.has(nextKey)) return;
      void fetcherRef
        .current(nextParams, controller.signal)
        .then((nextRes) => {
          if (!controller.signal.aborted) {
            setLruCache(cache, nextKey, nextRes, maxCacheEntries);
          }
        })
        .catch(() => undefined);
    };

    const cached = cache.get(paramsKey);
    if (cached) {
      setLruCache(cache, paramsKey, cached, maxCacheEntries);
      setData(cached);
      setError(null);
      setLoading(false);
      prefetchNext(cached.page ?? stableParams.page, cached.total_pages ?? 1);
      return () => controller.abort();
    }

    setLoading(true);
    setError(null);

    fetcherRef
      .current(stableParams, controller.signal)
      .then((res) => {
        if (controller.signal.aborted) return;
        setLruCache(cache, paramsKey, res, maxCacheEntries);
        setData(res);
        setError(null);
        setLoading(false);
        prefetchNext(res.page ?? stableParams.page, res.total_pages ?? 1);
      })
      .catch((err) => {
        if (controller.signal.aborted) return;
        setLoading(false);
        setError(err instanceof Error ? err.message : errorFallback);
      });

    return () => controller.abort();
  }, [enabled, errorFallback, maxCacheEntries, paramsKey, reloadTick, stableParams]);

  return { data, loading, error, refresh };
}
