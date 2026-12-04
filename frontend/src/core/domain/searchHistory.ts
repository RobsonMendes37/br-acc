const RECENT_SEARCHES_KEY = "bracc_recent_searches";
const RECENT_ENTITIES_KEY = "bracc_recent_entities";
const MAX_RECENT_SEARCHES = 10;
const MAX_RECENT_ENTITIES = 8;

export interface RecentSearchItem {
  id: string;
  query: string;
  entityType: string;
  resultCount: number;
  timestamp: string;
}

export interface RecentEntityItem {
  id: string;
  name: string;
  type: string;
  document?: string | null;
  timestamp: string;
}

function readJsonArray<T>(key: string): T[] {
  try {
    const raw = localStorage.getItem(key);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? (parsed as T[]) : [];
  } catch {
    return [];
  }
}

function writeJsonArray<T>(key: string, items: T[]): void {
  try {
    localStorage.setItem(key, JSON.stringify(items));
  } catch {
    /* ignore storage limits in private mode */
  }
}

export function readRecentSearches(): RecentSearchItem[] {
  return readJsonArray<RecentSearchItem>(RECENT_SEARCHES_KEY);
}

export function recordRecentSearch(entry: {
  query: string;
  entityType: string;
  resultCount: number;
}): RecentSearchItem[] {
  const cleanQuery = entry.query.trim();
  if (!cleanQuery) return readRecentSearches();

  const key = `${cleanQuery.toLowerCase()}::${entry.entityType}`;
  const current = readRecentSearches().filter(
    (item) => `${item.query.trim().toLowerCase()}::${item.entityType}` !== key,
  );
  const next: RecentSearchItem[] = [
    {
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
      query: cleanQuery,
      entityType: entry.entityType,
      resultCount: entry.resultCount,
      timestamp: new Date().toISOString(),
    },
    ...current,
  ].slice(0, MAX_RECENT_SEARCHES);

  writeJsonArray(RECENT_SEARCHES_KEY, next);
  return next;
}

export function removeRecentSearch(id: string): RecentSearchItem[] {
  const next = readRecentSearches().filter((item) => item.id !== id);
  writeJsonArray(RECENT_SEARCHES_KEY, next);
  return next;
}

export function clearRecentSearches(): RecentSearchItem[] {
  writeJsonArray<RecentSearchItem>(RECENT_SEARCHES_KEY, []);
  return [];
}

export function readRecentEntities(): RecentEntityItem[] {
  return readJsonArray<RecentEntityItem>(RECENT_ENTITIES_KEY);
}

export function recordRecentEntity(entity: {
  id: string;
  name: string;
  type: string;
  document?: string | null;
}): RecentEntityItem[] {
  if (!entity.id) return readRecentEntities();
  const current = readRecentEntities().filter((item) => item.id !== entity.id);
  const next: RecentEntityItem[] = [
    {
      id: entity.id,
      name: entity.name,
      type: entity.type,
      document: entity.document ?? null,
      timestamp: new Date().toISOString(),
    },
    ...current,
  ].slice(0, MAX_RECENT_ENTITIES);

  writeJsonArray(RECENT_ENTITIES_KEY, next);
  return next;
}

export function removeRecentEntity(id: string): RecentEntityItem[] {
  const next = readRecentEntities().filter((item) => item.id !== id);
  writeJsonArray(RECENT_ENTITIES_KEY, next);
  return next;
}

export function clearRecentEntities(): RecentEntityItem[] {
  writeJsonArray<RecentEntityItem>(RECENT_ENTITIES_KEY, []);
  return [];
}
