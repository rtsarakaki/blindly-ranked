import {
  MATCH_CANDIDATES as FOOTBALL_MATCH,
  RANK_SLOTS as FOOTBALL_SLOTS,
  RANKING_CRITERIA as FOOTBALL_CRITERIA,
  drawMatchCandidates as drawFootballCandidates,
  filterMatchPool as filterFootballPool,
  filterPhotoReady as filterFootballPhotoReady,
  formatCriterionLabel as formatFootballCriterionLabel,
  formatCriterionObjective as formatFootballCriterionObjective,
  formatCriterionValue as formatFootballCriterionValue,
  getCriterionValue as getFootballCriterionValue,
  getSlotCorrectness as getFootballSlotCorrectness,
  isAscendingCriterion as isFootballAscending,
  isOrderedByCriterion as isFootballOrdered,
  type Player,
  type PositionFilter,
  type RankingCriterion as FootballCriterion,
} from "@/lib/players";

export type GameCategory =
  | "football"
  | "actors"
  | "actresses"
  | "films"
  | "songs";

export type GameMode = "metric" | "favorites";

/** How metric challenges present the drawn set. Favorites always use sequential. */
export type MetricPresentation = "sequential" | "board";

export type PersonItem = {
  id: string;
  name: string;
  birthYear: number | null;
  /** Height in centimeters for sorting; null when unknown. */
  heightCm: number | null;
  /** Calendar year of first credited film; null when unknown. */
  firstFilmYear: number | null;
  photo: string;
  photoOk?: boolean;
  wikipediaTitle?: string;
  photoSource?: string | null;
};

export type FilmItem = {
  id: string;
  title: string;
  name: string;
  boxOffice: number;
  releaseYear: number;
  photo: string;
  photoOk?: boolean;
  wikipediaTitle?: string;
  photoSource?: string | null;
};

export type SongItem = {
  id: string;
  title: string;
  name: string;
  artist: string;
  releaseYear: number;
  spotifyStreams: number;
  youtubeVideoId: string | null;
  photo: string;
  photoOk?: boolean;
  mediaOk?: boolean;
  wikipediaTitle?: string;
  photoSource?: string | null;
};

export type CatalogItem = Player | PersonItem | FilmItem | SongItem;

export type ActorCriterion = "birthYear" | "heightCm" | "firstFilmYear";
export type ActressCriterion = "birthYear" | "heightCm" | "firstFilmYear";
export type FilmCriterion = "boxOffice" | "releaseYear";
export type SongCriterion = "spotifyStreams" | "releaseYear";

export type AnyCriterion =
  | FootballCriterion
  | ActorCriterion
  | ActressCriterion
  | FilmCriterion
  | SongCriterion
  | "favorites";

export const FAVORITES_DRAW = 20;
export const FAVORITES_SLOTS = 10;
export const METRIC_DRAW = FOOTBALL_MATCH;
export const METRIC_SLOTS = FOOTBALL_SLOTS;

export const GAME_CATEGORIES: readonly GameCategory[] = [
  "football",
  "actors",
  "actresses",
  "films",
  "songs",
] as const;

export type CategoryMeta = {
  id: GameCategory;
  label: string;
  eyebrow: string;
  tagline: string;
  /** Short celebration title when metric ranking is perfect. */
  perfectTitle: string;
};

export const CATEGORY_META: Record<GameCategory, CategoryMeta> = {
  football: {
    id: "football",
    label: "Futebol",
    eyebrow: "Placar às cegas",
    tagline: "Estádio noturno — ordene lendas sem ver os números.",
    perfectTitle: "Placar limpo",
  },
  actors: {
    id: "actors",
    label: "Atores de Hollywood",
    eyebrow: "Hollywood · premiere",
    tagline: "Tapete vermelho — idade, altura e estreia sob os holofotes.",
    perfectTitle: "Premiere perfeita",
  },
  actresses: {
    id: "actresses",
    label: "Atrizes de Hollywood",
    eyebrow: "Hollywood · premiere",
    tagline: "Noir glamouroso — idade, altura e estreia sob os holofotes.",
    perfectTitle: "Premiere perfeita",
  },
  films: {
    id: "films",
    label: "Filmes",
    eyebrow: "Sala escura",
    tagline: "Marquee de cinema — bilheteria e ano de lançamento.",
    perfectTitle: "Cartaz perfeito",
  },
  songs: {
    id: "songs",
    label: "Músicas",
    eyebrow: "Palco e vinil",
    tagline: "Ouça o clip, esconda as streams — e ranqueie de ouvido.",
    perfectTitle: "Hit perfeito",
  },
};

export function criteriaForCategory(category: GameCategory): AnyCriterion[] {
  if (category === "football") {
    return [...FOOTBALL_CRITERIA];
  }
  if (category === "actors" || category === "actresses") {
    return ["birthYear", "heightCm", "firstFilmYear"];
  }
  if (category === "films") {
    return ["boxOffice", "releaseYear"];
  }
  return ["spotifyStreams", "releaseYear"];
}

export function isPhotoOk(item: CatalogItem): boolean {
  if (typeof item.photoOk === "boolean") {
    return item.photoOk;
  }
  return item.photo.endsWith(".jpg");
}

export function displayName(item: CatalogItem): string {
  if ("title" in item && typeof item.title === "string" && item.title) {
    return item.title;
  }
  return item.name;
}

export function displaySubtitle(
  item: CatalogItem,
  category: GameCategory,
): string | null {
  if (category === "football" && "nationality" in item) {
    return `${item.nationality}${"position" in item ? ` · ${item.position}` : ""}`;
  }
  if (category === "songs" && "artist" in item) {
    return item.artist;
  }
  if (category === "actors" || category === "actresses") {
    return "Hollywood";
  }
  // Films: do not return releaseYear/boxOffice — both are ranking metrics and
  // must stay hidden until slot reveal (sequential current card + board tray).
  return null;
}

export function youtubeId(item: CatalogItem): string | null {
  if ("youtubeVideoId" in item && typeof item.youtubeVideoId === "string") {
    return item.youtubeVideoId;
  }
  return null;
}

function hasValidYear(value: number | null | undefined): boolean {
  return typeof value === "number" && Number.isFinite(value) && value > 0;
}

function personEligible(
  pool: PersonItem[],
  criterion: AnyCriterion,
): PersonItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "birthYear") {
      return hasValidYear(item.birthYear);
    }
    if (criterion === "heightCm") {
      return typeof item.heightCm === "number" && item.heightCm >= 1;
    }
    if (criterion === "firstFilmYear") {
      return hasValidYear(item.firstFilmYear);
    }
    return true;
  });
}

function filmEligible(pool: FilmItem[], criterion: AnyCriterion): FilmItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "boxOffice") {
      return typeof item.boxOffice === "number" && item.boxOffice > 0;
    }
    if (criterion === "releaseYear") {
      return hasValidYear(item.releaseYear);
    }
    return true;
  });
}

function songEligible(
  pool: SongItem[],
  criterion: AnyCriterion,
  requirePlayer: boolean,
): SongItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (requirePlayer && !item.youtubeVideoId) {
      return false;
    }
    if (criterion === "spotifyStreams") {
      return (
        typeof item.spotifyStreams === "number" && item.spotifyStreams >= 1
      );
    }
    if (criterion === "releaseYear") {
      return hasValidYear(item.releaseYear);
    }
    return true;
  });
}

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

export type CatalogPools = {
  football: Player[];
  actors: PersonItem[];
  actresses: PersonItem[];
  films: FilmItem[];
  songs: SongItem[];
};

export function filterEligible(
  pools: CatalogPools,
  category: GameCategory,
  criterion: AnyCriterion,
  mode: GameMode,
  positionFilter: PositionFilter = "ALL",
): CatalogItem[] {
  if (category === "football") {
    if (mode === "favorites") {
      return filterFootballPhotoReady(pools.football);
    }
    return filterFootballPool(
      pools.football,
      positionFilter,
      criterion as FootballCriterion,
    );
  }
  if (category === "actors") {
    return personEligible(
      pools.actors,
      mode === "favorites" ? "favorites" : criterion,
    );
  }
  if (category === "actresses") {
    return personEligible(
      pools.actresses,
      mode === "favorites" ? "favorites" : criterion,
    );
  }
  if (category === "films") {
    return filmEligible(
      pools.films,
      mode === "favorites" ? "favorites" : criterion,
    );
  }
  return songEligible(
    pools.songs,
    mode === "favorites" ? "favorites" : criterion,
    mode === "metric",
  );
}

export function drawForMatch(
  pools: CatalogPools,
  category: GameCategory,
  criterion: AnyCriterion,
  mode: GameMode,
  positionFilter: PositionFilter = "ALL",
): CatalogItem[] {
  const size = mode === "favorites" ? FAVORITES_DRAW : METRIC_DRAW;
  if (category === "football" && mode === "metric") {
    return drawFootballCandidates(
      pools.football,
      positionFilter,
      criterion as FootballCriterion,
    );
  }
  const eligible = filterEligible(
    pools,
    category,
    criterion,
    mode,
    positionFilter,
  );
  if (eligible.length === 0) {
    return [];
  }
  return shuffleFisherYates(eligible).slice(0, Math.min(size, eligible.length));
}

export function rankSlotsForMode(mode: GameMode): number {
  return mode === "favorites" ? FAVORITES_SLOTS : METRIC_SLOTS;
}

export function emptySlots(mode: GameMode): Array<CatalogItem | null> {
  return Array.from({ length: rankSlotsForMode(mode) }, () => null);
}

export function isAscendingCriterion(
  category: GameCategory,
  criterion: AnyCriterion,
): boolean {
  if (criterion === "favorites") {
    return false;
  }
  if (category === "football") {
    return isFootballAscending(criterion as FootballCriterion);
  }
  return (
    criterion === "birthYear" ||
    criterion === "releaseYear" ||
    criterion === "firstFilmYear"
  );
}

export function getMetricValue(
  item: CatalogItem,
  category: GameCategory,
  criterion: AnyCriterion,
): number {
  if (category === "football") {
    return getFootballCriterionValue(item as Player, criterion as FootballCriterion);
  }
  if (criterion === "birthYear" && "birthYear" in item) {
    return item.birthYear ?? 0;
  }
  if (criterion === "heightCm" && "heightCm" in item) {
    return item.heightCm ?? 0;
  }
  if (criterion === "firstFilmYear" && "firstFilmYear" in item) {
    return item.firstFilmYear ?? 0;
  }
  if (criterion === "boxOffice" && "boxOffice" in item) {
    return item.boxOffice;
  }
  if (criterion === "releaseYear" && "releaseYear" in item) {
    return item.releaseYear;
  }
  if (criterion === "spotifyStreams" && "spotifyStreams" in item) {
    return item.spotifyStreams;
  }
  return 0;
}

export function formatCriterionLabel(
  category: GameCategory,
  criterion: AnyCriterion,
): string {
  if (criterion === "favorites") {
    return "Favoritos";
  }
  if (category === "football") {
    return formatFootballCriterionLabel(criterion as FootballCriterion);
  }
  if (criterion === "birthYear") {
    return "Ano de nascimento";
  }
  if (criterion === "heightCm") {
    return "Altura";
  }
  if (criterion === "firstFilmYear") {
    return "Ano do primeiro filme";
  }
  if (criterion === "boxOffice") {
    return "Bilheteria";
  }
  if (criterion === "releaseYear") {
    return "Ano de lançamento";
  }
  if (criterion === "spotifyStreams") {
    return "Streams / downloads";
  }
  return String(criterion);
}

/** Home / category picker — brand-forward, not mode-specific. */
export function homeHeadline(): string {
  return "Escolha o universo";
}

/** Mode/config setup title after a category is chosen. */
export function setupModeHeadline(mode: GameMode): string {
  if (mode === "favorites") {
    return "Monte seu top 10";
  }
  return "Escolha seu desafio";
}

/**
 * In-match header title. Metric challenges use criterion-specific copy;
 * favorites is always a personal top 10.
 */
export function matchHeadline(
  mode: GameMode,
  category: GameCategory,
  criterion: AnyCriterion,
): string {
  if (mode === "favorites" || criterion === "favorites") {
    return "Monte seu top 10";
  }
  if (category === "football") {
    if (criterion === "goals") {
      return "Ordene pelos gols";
    }
    if (criterion === "appearances") {
      return "Ordene pelas partidas";
    }
    if (criterion === "cleanSheets") {
      return "Ordene os clean sheets";
    }
    if (criterion === "birthYear") {
      return "Ordene pela idade";
    }
  }
  if (criterion === "birthYear") {
    return "Ordene pela idade";
  }
  if (criterion === "heightCm") {
    return "Ordene pela altura";
  }
  if (criterion === "firstFilmYear") {
    return "Ordene pela estreia";
  }
  if (criterion === "boxOffice") {
    return "Ordene a bilheteria";
  }
  if (criterion === "releaseYear") {
    return "Ordene o lançamento";
  }
  if (criterion === "spotifyStreams") {
    return "Ordene as streams";
  }
  return "Acerte a ordem";
}

export function formatCriterionObjective(
  category: GameCategory,
  criterion: AnyCriterion,
): string {
  if (criterion === "favorites") {
    return "Monte seu top 10 pessoal (sem ordem certa por números)";
  }
  if (category === "football") {
    return formatFootballCriterionObjective(criterion as FootballCriterion);
  }
  if (criterion === "birthYear") {
    return "Ordene do mais velho para o mais novo";
  }
  if (criterion === "heightCm") {
    return "Ordene do mais alto para o mais baixo";
  }
  if (criterion === "firstFilmYear") {
    return "Ordene de quem estreou antes para quem estreou depois";
  }
  if (criterion === "boxOffice") {
    return "Ordene da maior para a menor bilheteria";
  }
  if (criterion === "releaseYear") {
    return "Ordene do mais antigo para o mais recente";
  }
  if (criterion === "spotifyStreams") {
    return "Ordene do maior para o menor em streams";
  }
  return "";
}

export function formatMetricValue(
  item: CatalogItem,
  category: GameCategory,
  criterion: AnyCriterion,
): string {
  if (category === "football") {
    return formatFootballCriterionValue(item as Player, criterion as FootballCriterion);
  }
  const value = getMetricValue(item, category, criterion);
  if (criterion === "birthYear") {
    return `Nasc. ${value}`;
  }
  if (criterion === "heightCm") {
    const meters = value / 100;
    return `${meters.toFixed(2).replace(".", ",")} m`;
  }
  if (criterion === "firstFilmYear") {
    return `Estreia ${value}`;
  }
  if (criterion === "boxOffice") {
    if (value >= 1_000_000_000) {
      return `US$ ${(value / 1_000_000_000).toFixed(1)} bi`;
    }
    if (value >= 1_000_000) {
      return `US$ ${Math.round(value / 1_000_000)} mi`;
    }
    return `US$ ${value.toLocaleString("en-US")}`;
  }
  if (criterion === "releaseYear") {
    return String(value);
  }
  if (criterion === "spotifyStreams") {
    if (value >= 1_000_000_000) {
      return `${(value / 1_000_000_000).toFixed(1)} bi streams`;
    }
    return `${Math.round(value / 1_000_000)} mi streams`;
  }
  return String(value);
}

export function isOrderedByMetric(
  slots: CatalogItem[],
  category: GameCategory,
  criterion: AnyCriterion,
): boolean {
  if (category === "football") {
    return isFootballOrdered(slots as Player[], criterion as FootballCriterion);
  }
  const ascending = isAscendingCriterion(category, criterion);
  for (let i = 1; i < slots.length; i += 1) {
    const prev = slots[i - 1];
    const curr = slots[i];
    if (!prev || !curr) {
      return false;
    }
    const prevValue = getMetricValue(prev, category, criterion);
    const currValue = getMetricValue(curr, category, criterion);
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

export function getSlotCorrectness(
  slots: CatalogItem[],
  category: GameCategory,
  criterion: AnyCriterion,
): boolean[] {
  if (category === "football") {
    return getFootballSlotCorrectness(
      slots as Player[],
      criterion as FootballCriterion,
    );
  }
  const ascending = isAscendingCriterion(category, criterion);
  const sortedValues = slots
    .map((item) => getMetricValue(item, category, criterion))
    .sort((a, b) => (ascending ? a - b : b - a));
  return slots.map(
    (item, index) =>
      getMetricValue(item, category, criterion) === sortedValues[index],
  );
}

export function countFilled(slots: Array<CatalogItem | null>): number {
  return slots.filter((slot) => slot !== null).length;
}

export function photoReadyCount(items: CatalogItem[]): number {
  return items.filter((item) => isPhotoOk(item)).length;
}
