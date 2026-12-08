export type PlayerPosition = "GK" | "DF" | "MF" | "FW";

export type Player = {
  id: string;
  name: string;
  wikipediaTitle: string;
  position: PlayerPosition;
  nationality: string;
  goals: number;
  appearances: number;
  cleanSheets: number | null;
  /** Approximate year of birth; null when unknown. */
  birthYear: number | null;
  /** Senior national teams represented (e.g. ["Brazil"]). Optional; does not affect draw filters. */
  nationalTeams?: string[];
  photo: string;
  photoSource: string | null;
  /** True when a real JPG photo exists and is usable (not an SVG placeholder). */
  photoOk?: boolean;
};

export type PlayersDataset = {
  version: number;
  count: number;
  players: Player[];
};

/** Default draw / slot size when callers omit an explicit count. */
export const MATCH_CANDIDATES = 6;
export const RANK_SLOTS = 6;

export type PositionFilter = PlayerPosition | "ALL";

export type RankingCriterion =
  | "goals"
  | "appearances"
  | "cleanSheets"
  | "birthYear";

export const PLAYER_POSITIONS: readonly PlayerPosition[] = ["GK", "DF", "MF", "FW"];

export const RANKING_CRITERIA: readonly RankingCriterion[] = [
  "goals",
  "appearances",
  "cleanSheets",
  "birthYear",
];

export function shuffleFisherYates<T>(items: T[]): T[] {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    const current = copy[i];
    copy[i] = copy[j] as T;
    copy[j] = current as T;
  }
  return copy;
}

export function isPhotoOk(player: Player): boolean {
  if (typeof player.photoOk === "boolean") {
    return player.photoOk;
  }
  // Fallback if JSON was rewritten mid-download without the flag yet.
  return player.photo.endsWith(".jpg");
}

export function filterPhotoReady(pool: Player[]): Player[] {
  return pool.filter((player) => isPhotoOk(player));
}

export function filterPoolByPosition(
  pool: Player[],
  filter: PositionFilter,
): Player[] {
  if (filter === "ALL") {
    return pool;
  }
  return pool.filter((player) => player.position === filter);
}

/** Clean sheets ranking always draws from goalkeepers with cleanSheets data. */
export function resolvePositionFilter(
  filter: PositionFilter,
  criterion: RankingCriterion,
): PositionFilter {
  if (criterion === "cleanSheets") {
    return "GK";
  }
  return filter;
}

/** Eligible match pool: photoOk, criterion constraints, then position filter. */
export function filterMatchPool(
  pool: Player[],
  filter: PositionFilter = "ALL",
  criterion: RankingCriterion = "goals",
): Player[] {
  const position = resolvePositionFilter(filter, criterion);
  let eligible = filterPoolByPosition(filterPhotoReady(pool), position);
  if (criterion === "goals") {
    eligible = eligible.filter((player) => player.goals >= 1);
  } else if (criterion === "appearances") {
    eligible = eligible.filter((player) => player.appearances >= 1);
  } else if (criterion === "cleanSheets") {
    eligible = eligible.filter(
      (player) => player.cleanSheets !== null && player.cleanSheets >= 1,
    );
  } else if (criterion === "birthYear") {
    eligible = eligible.filter(
      (player) => player.birthYear !== null && player.birthYear > 0,
    );
  }
  return eligible;
}

export function drawMatchCandidates(
  pool: Player[],
  filter: PositionFilter = "ALL",
  criterion: RankingCriterion = "goals",
  count: number = MATCH_CANDIDATES,
): Player[] {
  const filtered = filterMatchPool(pool, filter, criterion);
  if (filtered.length === 0) {
    return [];
  }
  const size = Math.max(1, Math.floor(count));
  return shuffleFisherYates(filtered).slice(
    0,
    Math.min(size, filtered.length),
  );
}

/** Birth year ranks ascending (oldest first); other metrics rank descending. */
export function isAscendingCriterion(criterion: RankingCriterion): boolean {
  return criterion === "birthYear";
}

export function getCriterionValue(
  player: Player,
  criterion: RankingCriterion,
): number {
  if (criterion === "goals") {
    return player.goals;
  }
  if (criterion === "appearances") {
    return player.appearances;
  }
  if (criterion === "birthYear") {
    return player.birthYear ?? 0;
  }
  return player.cleanSheets ?? 0;
}

export function formatCriterionLabel(criterion: RankingCriterion): string {
  if (criterion === "goals") {
    return "Gols marcados";
  }
  if (criterion === "appearances") {
    return "Quantidade de partidas";
  }
  if (criterion === "birthYear") {
    return "Ano de nascimento";
  }
  return "Partidas sem sofrer gols";
}

export function formatCriterionObjective(criterion: RankingCriterion): string {
  if (criterion === "goals") {
    return "Ordene do maior para o menor em gols";
  }
  if (criterion === "appearances") {
    return "Ordene do maior para o menor em partidas";
  }
  if (criterion === "birthYear") {
    return "Ordene do mais velho para o mais novo";
  }
  return "Ordene do maior para o menor em partidas sem sofrer gols";
}

export function formatCriterionValue(
  player: Player,
  criterion: RankingCriterion,
): string {
  const value = getCriterionValue(player, criterion);
  if (criterion === "goals") {
    return `${value} gols`;
  }
  if (criterion === "appearances") {
    return `${value} partidas`;
  }
  if (criterion === "birthYear") {
    return `Nasc. ${value}`;
  }
  return `${value} sem sofrer gol`;
}

/** Ideal order: descending for stats, ascending (oldest→newest) for birthYear. */
export function isOrderedByCriterion(
  slots: Player[],
  criterion: RankingCriterion,
): boolean {
  const ascending = isAscendingCriterion(criterion);
  for (let i = 1; i < slots.length; i += 1) {
    const prev = slots[i - 1];
    const curr = slots[i];
    if (!prev || !curr) {
      return false;
    }
    const prevValue = getCriterionValue(prev, criterion);
    const currValue = getCriterionValue(curr, criterion);
    if (ascending) {
      if (currValue < prevValue) {
        return false;
      }
    } else if (currValue > prevValue) {
      return false;
    }
  }
  return true;
}

/** @deprecated Prefer isOrderedByCriterion */
export function isDescendingByCriterion(
  slots: Player[],
  criterion: RankingCriterion,
): boolean {
  return isOrderedByCriterion(slots, criterion);
}

/** Per-slot: value matches the ideal sorted multiset at that index. */
export function getSlotCorrectness(
  slots: Player[],
  criterion: RankingCriterion,
): boolean[] {
  const ascending = isAscendingCriterion(criterion);
  const sortedValues = slots
    .map((player) => getCriterionValue(player, criterion))
    .sort((a, b) => (ascending ? a - b : b - a));
  return slots.map(
    (player, index) => getCriterionValue(player, criterion) === sortedValues[index],
  );
}

export function emptyRankSlots(count: number = RANK_SLOTS): Array<Player | null> {
  return Array.from({ length: Math.max(1, Math.floor(count)) }, () => null);
}

export function countFilledSlots(slots: Array<Player | null>): number {
  return slots.filter((slot) => slot !== null).length;
}

const POSITION_LABELS: Record<PlayerPosition, string> = {
  GK: "Goleiro",
  DF: "Defensor",
  MF: "Meio campo",
  FW: "Atacante",
};

export function formatPositionLabel(position: PlayerPosition): string {
  return POSITION_LABELS[position];
}

export function formatFilterLabel(filter: PositionFilter): string {
  if (filter === "ALL") {
    return "Todas";
  }
  return formatPositionLabel(filter);
}

export function formatStatLine(player: Player): string {
  if (player.position === "GK") {
    return `${player.appearances} jogos · ${player.cleanSheets ?? 0} clean sheets`;
  }
  return `${player.appearances} jogos · ${player.goals} gols`;
}
