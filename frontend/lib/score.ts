import {
  GAME_CATEGORIES,
  type AnyCriterion,
  type GameCategory,
} from "@/lib/catalog";
import { isMathLevel, type MathLevel } from "@/lib/math";
import type { PositionFilter } from "@/lib/players";

/** Points for a full board when the clock is spent. */
export const SCORE_ACCURACY_POINTS = 1000;

/** Extra points for a full board confirmed as the clock starts. */
export const SCORE_SPEED_POINTS = 500;

/**
 * Math is the only category with a difficulty grade.
 * The grade multiplies the match; it is not a separate average bucket.
 */
export const MATH_SCORE_FACTOR: Record<MathLevel, number> = {
  easy: 1,
  medium: 1.5,
  hard: 2,
};

const STORAGE_KEY = "blindly-ranked.scores.v1";
const MATH_LEAF = "board";

export type ScoreLeaf = {
  best: number;
  correct: number;
  slots: number;
  elapsedSeconds: number;
};

export type CategoryBoard = {
  leaves: Record<string, ScoreLeaf>;
};

export type ScoreBook = {
  version: 1;
  categories: Partial<Record<GameCategory, CategoryBoard>>;
};

export type MatchScoreInput = {
  category: GameCategory;
  criterion: AnyCriterion;
  /** Football position filter used for the match. Null everywhere else. */
  position: PositionFilter | null;
  correct: number;
  slots: number;
  elapsedSeconds: number;
  limitSeconds: number;
};

export type RecordedScore = {
  book: ScoreBook;
  awarded: number;
  correct: number;
  slots: number;
  elapsedSeconds: number;
  /** True when this match replaced the stored best for its line. */
  improved: boolean;
  leafBest: number;
  categoryScore: number;
  leafKey: string;
};

const CATEGORY_IDS = new Set<string>(GAME_CATEGORIES);

export const SERVER_LOBBY_SCORES: Record<GameCategory, number> = Object.fromEntries(
  GAME_CATEGORIES.map((id) => [id, 0]),
) as Record<GameCategory, number>;

export function emptyScoreBook(): ScoreBook {
  return { version: 1, categories: {} };
}

export function difficultyFactor(
  category: GameCategory,
  criterion: AnyCriterion,
): number {
  if (category === "math" && isMathLevel(criterion)) {
    return MATH_SCORE_FACTOR[criterion];
  }
  return 1;
}

/**
 * Match points.
 * Accuracy is the share of slots in the right place.
 * Speed is the share of the clock still left at confirm, and only scales the same accuracy.
 * A wrong board scores 0 even if it was fast.
 */
export function scoreMatch(input: {
  correct: number;
  slots: number;
  elapsedSeconds: number;
  limitSeconds: number;
  difficulty: number;
}): number {
  if (input.slots <= 0 || input.limitSeconds <= 0) {
    return 0;
  }
  const slots = input.slots;
  const correct = clampCount(input.correct, slots);
  const accuracy = correct / slots;
  const elapsed = clampSeconds(input.elapsedSeconds, input.limitSeconds);
  const speed = 1 - elapsed / input.limitSeconds;
  const difficulty = input.difficulty > 0 ? input.difficulty : 1;
  const raw =
    accuracy * (SCORE_ACCURACY_POINTS + speed * SCORE_SPEED_POINTS) * difficulty;
  return Math.round(raw);
}

export function scoreLeafKey(input: {
  category: GameCategory;
  criterion: AnyCriterion;
  position: PositionFilter | null;
}): string {
  if (input.category === "football") {
    return `${input.position ?? "ALL"}:${input.criterion}`;
  }
  if (input.category === "math") {
    return MATH_LEAF;
  }
  return input.criterion;
}

/**
 * Category score shown on the lobby.
 * Each internal line keeps only its highest match. A later match never adds to that number.
 * The category score is the average of those kept highs: one per metric, and in
 * football one per position (itself the average of that position's metric highs).
 * Unplayed lines stay out of the average. No saved match means 0.
 */
export function categoryScoreOf(book: ScoreBook, category: GameCategory): number {
  const leaves = book.categories[category]?.leaves;
  if (!leaves) {
    return 0;
  }
  const entries = Object.entries(leaves);
  if (entries.length === 0) {
    return 0;
  }
  if (category === "football") {
    const byPosition = new Map<string, number[]>();
    for (const [key, leaf] of entries) {
      const position = key.split(":")[0] || key;
      const group = byPosition.get(position) ?? [];
      group.push(leaf.best);
      byPosition.set(position, group);
    }
    const positionScores = [...byPosition.values()].map((bests) => average(bests));
    return Math.round(average(positionScores));
  }
  return Math.round(average(entries.map(([, leaf]) => leaf.best)));
}

export function lobbyScores(book: ScoreBook): Record<GameCategory, number> {
  if (Object.keys(book.categories).length === 0) {
    return SERVER_LOBBY_SCORES;
  }
  const scores = { ...SERVER_LOBBY_SCORES };
  for (const id of GAME_CATEGORIES) {
    scores[id] = categoryScoreOf(book, id);
  }
  return scores;
}

export function applyMatchScore(
  book: ScoreBook,
  input: MatchScoreInput,
): RecordedScore {
  const slots = Math.max(0, Math.floor(input.slots));
  const correct = clampCount(input.correct, slots);
  const limitSeconds = input.limitSeconds > 0 ? input.limitSeconds : 0;
  const elapsedSeconds = clampSeconds(input.elapsedSeconds, limitSeconds);
  const awarded = scoreMatch({
    correct,
    slots,
    elapsedSeconds,
    limitSeconds,
    difficulty: difficultyFactor(input.category, input.criterion),
  });
  const leafKey = scoreLeafKey(input);
  const current = book.categories[input.category] ?? { leaves: {} };
  const previous = current.leaves[leafKey];
  const improved = previous === undefined || awarded > previous.best;
  if (!improved && previous) {
    return {
      book,
      awarded,
      correct,
      slots,
      elapsedSeconds,
      improved: false,
      leafBest: previous.best,
      categoryScore: categoryScoreOf(book, input.category),
      leafKey,
    };
  }
  const leaf: ScoreLeaf = {
    best: awarded,
    correct,
    slots,
    elapsedSeconds,
  };
  const nextBook: ScoreBook = {
    version: 1,
    categories: {
      ...book.categories,
      [input.category]: {
        leaves: {
          ...current.leaves,
          [leafKey]: leaf,
        },
      },
    },
  };
  return {
    book: nextBook,
    awarded,
    correct,
    slots,
    elapsedSeconds,
    improved: true,
    leafBest: awarded,
    categoryScore: categoryScoreOf(nextBook, input.category),
    leafKey,
  };
}

export function formatScore(value: number): string {
  return Math.round(value).toLocaleString("pt-BR");
}

export function formatScoreFactor(value: number): string {
  return value.toLocaleString("pt-BR", { maximumFractionDigits: 1 });
}

/** Stable empty book for the server render. Do not mutate. */
export const EMPTY_SCORE_BOOK: ScoreBook = { version: 1, categories: {} };

const listeners = new Set<() => void>();
let cachedRaw: string | null | undefined;
let cachedBook: ScoreBook = EMPTY_SCORE_BOOK;
let cachedScores: Record<GameCategory, number> = SERVER_LOBBY_SCORES;

/** Highest saved note for one metric. Football averages that metric across positions already played. */
export function metricRecord(
  book: ScoreBook,
  category: GameCategory,
  criterion: AnyCriterion,
): number {
  const leaves = book.categories[category]?.leaves;
  if (!leaves) {
    return 0;
  }
  if (category === "football") {
    const suffix = `:${criterion}`;
    const bests: number[] = [];
    for (const [key, leaf] of Object.entries(leaves)) {
      if (key.endsWith(suffix)) {
        bests.push(leaf.best);
      }
    }
    return bests.length === 0 ? 0 : Math.round(average(bests));
  }
  if (category === "math") {
    return leaves[MATH_LEAF]?.best ?? 0;
  }
  return leaves[criterion]?.best ?? 0;
}

/** Highest-note average for one football position, including the mixed "Todas" line. */
export function positionRecord(book: ScoreBook, position: PositionFilter): number {
  const leaves = book.categories.football?.leaves;
  if (!leaves) {
    return 0;
  }
  const prefix = `${position}:`;
  const bests: number[] = [];
  for (const [key, leaf] of Object.entries(leaves)) {
    if (key.startsWith(prefix)) {
      bests.push(leaf.best);
    }
  }
  return bests.length === 0 ? 0 : Math.round(average(bests));
}

export function subscribeScores(listener: () => void): () => void {
  listeners.add(listener);
  const onStorage = (event: StorageEvent) => {
    if (event.key !== null && event.key !== STORAGE_KEY) {
      return;
    }
    cachedRaw = undefined;
    listener();
  };
  if (typeof window !== "undefined") {
    window.addEventListener("storage", onStorage);
  }
  return () => {
    listeners.delete(listener);
    if (typeof window !== "undefined") {
      window.removeEventListener("storage", onStorage);
    }
  };
}

export function serverScoreBook(): ScoreBook {
  return EMPTY_SCORE_BOOK;
}

export function scoreBookSnapshot(): ScoreBook {
  if (typeof window === "undefined") {
    return EMPTY_SCORE_BOOK;
  }
  let raw: string | null = null;
  try {
    raw = window.localStorage.getItem(STORAGE_KEY);
  } catch {
    return EMPTY_SCORE_BOOK;
  }
  if (raw === cachedRaw) {
    return cachedBook;
  }
  cachedRaw = raw;
  cachedBook = parseScoreBook(raw);
  cachedScores = lobbyScores(cachedBook);
  return cachedBook;
}

export function lobbyScoreSnapshot(): Record<GameCategory, number> {
  scoreBookSnapshot();
  return cachedScores;
}

export function readScoreBook(): ScoreBook {
  if (typeof window === "undefined") {
    return emptyScoreBook();
  }
  try {
    return parseScoreBook(window.localStorage.getItem(STORAGE_KEY));
  } catch {
    return emptyScoreBook();
  }
}

export function writeScoreBook(book: ScoreBook): void {
  const raw = JSON.stringify(book);
  cachedRaw = raw;
  cachedBook = book;
  cachedScores = lobbyScores(book);
  if (typeof window !== "undefined") {
    try {
      window.localStorage.setItem(STORAGE_KEY, raw);
    } catch {
      // Private mode or a full disk: this session still keeps the book in memory.
    }
  }
  for (const listener of listeners) {
    listener();
  }
}

export function persistMatchScore(input: MatchScoreInput): RecordedScore {
  const recorded = applyMatchScore(readScoreBook(), input);
  if (recorded.improved) {
    writeScoreBook(recorded.book);
  }
  return recorded;
}

function average(values: readonly number[]): number {
  if (values.length === 0) {
    return 0;
  }
  let total = 0;
  for (const value of values) {
    total += value;
  }
  return total / values.length;
}

function clampCount(value: number, slots: number): number {
  if (!Number.isFinite(value) || slots <= 0) {
    return 0;
  }
  return Math.min(slots, Math.max(0, Math.floor(value)));
}

function clampSeconds(value: number, limit: number): number {
  if (!Number.isFinite(value) || limit <= 0) {
    return 0;
  }
  return Math.min(limit, Math.max(0, value));
}

function parseScoreBook(raw: string | null): ScoreBook {
  if (!raw) {
    return emptyScoreBook();
  }
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw) as unknown;
  } catch {
    return emptyScoreBook();
  }
  if (!isRecord(parsed) || parsed.version !== 1 || !isRecord(parsed.categories)) {
    return emptyScoreBook();
  }
  const categories: ScoreBook["categories"] = {};
  for (const [categoryId, board] of Object.entries(parsed.categories)) {
    if (!CATEGORY_IDS.has(categoryId) || !isRecord(board) || !isRecord(board.leaves)) {
      continue;
    }
    const leaves: Record<string, ScoreLeaf> = {};
    for (const [key, leaf] of Object.entries(board.leaves)) {
      const parsedLeaf = parseLeaf(leaf);
      if (parsedLeaf) {
        leaves[key] = parsedLeaf;
      }
    }
    if (Object.keys(leaves).length > 0) {
      categories[categoryId as GameCategory] = { leaves };
    }
  }
  return { version: 1, categories };
}

function parseLeaf(value: unknown): ScoreLeaf | null {
  if (!isRecord(value)) {
    return null;
  }
  const best = finiteNumber(value.best);
  const correct = finiteNumber(value.correct);
  const slots = finiteNumber(value.slots);
  const elapsedSeconds = finiteNumber(value.elapsedSeconds);
  if (
    best === null ||
    correct === null ||
    slots === null ||
    elapsedSeconds === null ||
    best < 0 ||
    slots < 1
  ) {
    return null;
  }
  return {
    best: Math.round(best),
    correct: Math.max(0, Math.floor(correct)),
    slots: Math.floor(slots),
    elapsedSeconds,
  };
}

function finiteNumber(value: unknown): number | null {
  if (typeof value !== "number" || !Number.isFinite(value)) {
    return null;
  }
  return value;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
