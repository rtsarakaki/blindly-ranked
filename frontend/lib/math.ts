export const MATH_LEVELS = ["easy", "medium", "hard"] as const;
export type MathLevel = (typeof MATH_LEVELS)[number];

export type MathKind = "expression" | "equation" | "power";

export type MathItem = {
  id: string;
  /** Expression shown on the card. The numeric result stays hidden. */
  name: string;
  answer: number;
  /** Intrinsic difficulty of this problem, not the match the player picked. */
  tier: MathLevel;
  kind: MathKind;
  photo: string;
  photoOk: boolean;
};

/** Share of each problem tier inside a match of a given difficulty. */
export const MATH_TIER_MIX: Record<MathLevel, Record<MathLevel, number>> = {
  easy: { easy: 0.75, medium: 0.25, hard: 0 },
  medium: { easy: 0.4, medium: 0.4, hard: 0.2 },
  hard: { easy: 0.2, medium: 0.4, hard: 0.4 },
};

/** Fill-clock multiplier against the usual slot time. Math starts at double. */
export const MATH_TIME_FACTOR: Record<MathLevel, number> = {
  easy: 2,
  medium: 2.5,
  hard: 3,
};

export function isMathLevel(value: string): value is MathLevel {
  return (MATH_LEVELS as readonly string[]).includes(value);
}

export function mathLevelLabel(level: MathLevel): string {
  if (level === "easy") return "Fácil";
  if (level === "medium") return "Médio";
  return "Difícil";
}

export function mathMixLabel(level: MathLevel): string {
  if (level === "easy") return "75% fáceis e 25% médias";
  if (level === "medium") return "40% fáceis, 40% médias e 20% difíceis";
  return "20% fáceis, 40% médias e 40% difíceis";
}

export function mathKindLabel(kind: MathKind): string {
  if (kind === "equation") return "Equação";
  if (kind === "power") return "Potência";
  return "Conta";
}

export function formatMathAnswer(item: MathItem): string {
  const value = item.answer.toLocaleString("pt-BR");
  if (item.kind === "equation") return `x = ${value}`;
  return value;
}

export function mathTiersInMix(mode: MathLevel): MathLevel[] {
  return MATH_LEVELS.filter((level) => MATH_TIER_MIX[mode][level] > 0);
}

/**
 * Largest-remainder split of `count` slots.
 * Ties go to the heavier tier, then easy, medium, hard.
 */
export function mathQuotas(
  count: number,
  mode: MathLevel,
): Record<MathLevel, number> {
  const weights = MATH_TIER_MIX[mode];
  const parts = MATH_LEVELS.map((level) => {
    const exact = count * weights[level];
    const floor = Math.floor(exact);
    return {
      level,
      floor,
      remainder: exact - floor,
      weight: weights[level],
    };
  });
  const quotas: Record<MathLevel, number> = { easy: 0, medium: 0, hard: 0 };
  for (const part of parts) {
    quotas[part.level] = part.floor;
  }
  let left = count - parts.reduce((sum, part) => sum + part.floor, 0);
  const order = [...parts].sort((a, b) => {
    if (b.remainder !== a.remainder) return b.remainder - a.remainder;
    if (b.weight !== a.weight) return b.weight - a.weight;
    return MATH_LEVELS.indexOf(a.level) - MATH_LEVELS.indexOf(b.level);
  });
  for (const part of order) {
    if (left <= 0) break;
    if (part.weight === 0) continue;
    quotas[part.level] += 1;
    left -= 1;
  }
  return quotas;
}

function shuffle<T>(items: T[]): T[] {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    const current = copy[i];
    copy[i] = copy[j] as T;
    copy[j] = current as T;
  }
  return copy;
}

function takeFrom(
  bucket: MathItem[],
  n: number,
  answers: Set<number>,
  unique: boolean,
): MathItem[] {
  const chosen: MathItem[] = [];
  const rest: MathItem[] = [];
  for (const item of bucket) {
    if (chosen.length < n && (!unique || !answers.has(item.answer))) {
      chosen.push(item);
      answers.add(item.answer);
    } else {
      rest.push(item);
    }
  }
  bucket.splice(0, bucket.length, ...rest);
  return chosen;
}

/** Draw a board whose tier mix matches the chosen difficulty. */
export function drawMathProblems(
  pool: MathItem[],
  mode: MathLevel,
  count: number,
): MathItem[] {
  const size = Math.max(0, Math.floor(count));
  if (size === 0 || pool.length === 0) return [];
  const quotas = mathQuotas(size, mode);
  const buckets: Record<MathLevel, MathItem[]> = {
    easy: shuffle(pool.filter((item) => item.tier === "easy")),
    medium: shuffle(pool.filter((item) => item.tier === "medium")),
    hard: shuffle(pool.filter((item) => item.tier === "hard")),
  };
  const answers = new Set<number>();
  const picked: MathItem[] = [];
  for (const level of MATH_LEVELS) {
    picked.push(...takeFrom(buckets[level], quotas[level], answers, true));
  }
  const preference = [...MATH_LEVELS].sort(
    (a, b) => MATH_TIER_MIX[mode][b] - MATH_TIER_MIX[mode][a],
  );
  let missing = size - picked.length;
  for (const level of preference) {
    if (missing <= 0) break;
    const more = takeFrom(buckets[level], missing, answers, true);
    picked.push(...more);
    missing -= more.length;
  }
  for (const level of preference) {
    if (missing <= 0) break;
    const more = takeFrom(buckets[level], missing, answers, false);
    picked.push(...more);
    missing -= more.length;
  }
  return shuffle(picked).slice(0, size);
}
