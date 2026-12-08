import {
  MATCH_CANDIDATES as FOOTBALL_MATCH,
  RANKING_CRITERIA as FOOTBALL_CRITERIA,
  drawMatchCandidates as drawFootballCandidates,
  filterMatchPool as filterFootballPool,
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
  | "songs"
  | "countries"
  | "bands"
  | "clubs"
  | "games"
  | "heroes"
  | "elements";

/** Selectable ranking length for metric challenges (draw size = slot count). */
export const SLOT_COUNT_OPTIONS = [6, 8, 10] as const;
export type SlotCount = (typeof SLOT_COUNT_OPTIONS)[number];
export const DEFAULT_SLOT_COUNT: SlotCount = 6;

/** Seconds to fill the board before the order freezes. */
export const FILL_LIMIT_SECONDS: Record<SlotCount, number> = {
  6: 60,
  8: 75,
  10: 90,
};

/** Last seconds of the fill clock, shown in the warning color. */
export const FILL_CLOCK_URGENT_SECONDS = 20;

export function formatClockSeconds(totalSeconds: number): string {
  const safe = Math.max(0, Math.floor(totalSeconds));
  const minutes = Math.floor(safe / 60);
  const seconds = safe % 60;
  return `${String(minutes)}:${String(seconds).padStart(2, "0")}`;
}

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
  /** Public origin shown under the name, such as Brasil. */
  origin?: string;
};

export type FilmItem = {
  id: string;
  /** Brazilian Portuguese display title. */
  title: string;
  name: string;
  /** English original title (reference; photo ids stay English-based). */
  originalTitle?: string;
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

export type CountryItem = {
  id: string;
  name: string;
  population: number;
  foundingYear: number;
  region?: string;
  photo: string;
  photoOk?: boolean;
  wikipediaTitle?: string;
  photoSource?: string | null;
};

export type BandItem = {
  id: string;
  name: string;
  formedYear: number;
  longevityYears: number;
  activeEndYear?: number | null;
  origin?: string;
  photo: string;
  photoOk?: boolean;
  wikipediaTitle?: string;
  photoSource?: string | null;
};

export type ClubItem = {
  id: string;
  name: string;
  foundedYear: number;
  majorTitles: number;
  lastTitleYear: number;
  country?: string;
  photo: string;
  photoOk?: boolean;
  wikipediaTitle?: string;
  photoSource?: string | null;
};

export type GameItem = {
  id: string;
  title: string;
  name: string;
  releaseYear: number;
  photo: string;
  photoOk?: boolean;
  wikipediaTitle?: string | null;
  photoSource?: string | null;
};

export type HeroItem = {
  id: string;
  name: string;
  publisher: "DC" | "Marvel" | "Image";
  /** Character or team debut year. */
  year: number;
  /** Canonical height in centimeters; null for missing or variable heights. */
  heightCm: number | null;
  photo: string;
  photoOk?: boolean;
  photoSource?: string | null;
};

export type ElementItem = {
  id: string;
  name: string;
  symbol: string;
  /** Atomic number Z. Hidden until reveal. */
  atomicNumber: number;
  /** Mass number A of the principal isotope. Hidden until reveal. */
  massNumber: number;
  /** Chemical family label. Safe to show during play. */
  family: string;
  photo: string;
  photoOk?: boolean;
  photoSource?: string | null;
};

export type CatalogItem =
  | Player
  | PersonItem
  | FilmItem
  | SongItem
  | CountryItem
  | BandItem
  | ClubItem
  | GameItem
  | HeroItem
  | ElementItem;

export type ActorCriterion = "birthYear" | "heightCm" | "firstFilmYear";
export type ActressCriterion = "birthYear" | "heightCm" | "firstFilmYear";
export type FilmCriterion = "boxOffice" | "releaseYear";
export type SongCriterion = "spotifyStreams" | "releaseYear";
export type CountryCriterion = "population" | "foundingYear";
export type BandCriterion = "formedYear" | "longevityYears";
export type ClubCriterion = "foundedYear" | "majorTitles" | "lastTitleYear";
export type HeroCriterion = "year" | "heightCm";
export type ElementCriterion = "atomicNumber" | "massNumber";

export type AnyCriterion =
  | FootballCriterion
  | ActorCriterion
  | ActressCriterion
  | FilmCriterion
  | SongCriterion
  | CountryCriterion
  | BandCriterion
  | ClubCriterion
  | HeroCriterion
  | ElementCriterion;

/** @deprecated Prefer SlotCount / DEFAULT_SLOT_COUNT — kept as default draw size. */
export const METRIC_DRAW = FOOTBALL_MATCH;
/** @deprecated Prefer SlotCount / DEFAULT_SLOT_COUNT. */
export const METRIC_SLOTS = FOOTBALL_MATCH;

export const GAME_CATEGORIES: readonly GameCategory[] = [
  "football",
  "actors",
  "actresses",
  "films",
  "songs",
  "countries",
  "bands",
  "clubs",
  "games",
  "heroes",
  "elements",
] as const;

export type CategoryMeta = {
  id: GameCategory;
  /** Public path segment, e.g. `jogadores` → `/jogadores`. */
  slug: string;
  label: string;
  eyebrow: string;
  tagline: string;
  /** Unique search snippet for the category URL. */
  seoDescription: string;
  /** Short celebration title when metric ranking is perfect. */
  perfectTitle: string;
};

export const CATEGORY_META: Record<GameCategory, CategoryMeta> = {
  football: {
    id: "football",
    slug: "jogadores",
    label: "Jogadores de futebol",
    eyebrow: "Placar às cegas",
    tagline: "Estádio noturno — ordene jogadores sem ver os números.",
    seoDescription:
      "Ranking às cegas de jogadores de futebol. Ordene por gols, partidas, clean sheets ou idade — os números só aparecem na revelação.",
    perfectTitle: "Placar limpo",
  },
  actors: {
    id: "actors",
    slug: "atores",
    label: "Atores",
    eyebrow: "Cinema · premiere",
    tagline: "Tapete vermelho — Hollywood e Brasil, idade, altura e estreia.",
    seoDescription:
      "Ranking às cegas de atores. Ordene Hollywood e Brasil por idade, altura ou ano de estreia, sem ver os dados.",
    perfectTitle: "Premiere perfeita",
  },
  actresses: {
    id: "actresses",
    slug: "atrizes",
    label: "Atrizes",
    eyebrow: "Cinema · premiere",
    tagline: "Noir glamouroso — Hollywood e Brasil, idade, altura e estreia.",
    seoDescription:
      "Ranking às cegas de atrizes. Ordene Hollywood e Brasil por idade, altura ou ano de estreia, sem ver os dados.",
    perfectTitle: "Premiere perfeita",
  },
  films: {
    id: "films",
    slug: "filmes",
    label: "Filmes",
    eyebrow: "Sala escura",
    tagline: "Marquee de cinema — bilheteria e ano de lançamento.",
    seoDescription:
      "Ranking às cegas de filmes. Ordene por bilheteria ou ano de lançamento, com o placar escondido até o fim.",
    perfectTitle: "Cartaz perfeito",
  },
  songs: {
    id: "songs",
    slug: "musicas",
    label: "Músicas",
    eyebrow: "Palco e vinil",
    tagline: "Ouça o clip, esconda as streams — e ranqueie de ouvido.",
    seoDescription:
      "Ranking às cegas de músicas. Ouça o clipe e ordene por streams ou ano de lançamento, sem ver os números.",
    perfectTitle: "Hit perfeito",
  },
  countries: {
    id: "countries",
    slug: "paises",
    label: "Países",
    eyebrow: "Atlas noturno",
    tagline: "Cartografia às cegas — população e ano de fundação.",
    seoDescription:
      "Ranking às cegas de países. Ordene por população ou ano de fundação, com os dados ocultos até a revelação.",
    perfectTitle: "Mapa perfeito",
  },
  bands: {
    id: "bands",
    slug: "bandas",
    label: "Bandas",
    eyebrow: "Backstage âmbar",
    tagline: "Amplificadores no escuro — formação e longevidade.",
    seoDescription:
      "Ranking às cegas de bandas. Ordene por ano de formação ou tempo de duração, sem ver as datas.",
    perfectTitle: "Setlist perfeita",
  },
  clubs: {
    id: "clubs",
    slug: "times",
    label: "Times de futebol",
    eyebrow: "Arquibancada",
    tagline: "Crestes e taças — fundação, títulos e último troféu.",
    seoDescription:
      "Ranking às cegas de times de futebol. Ordene por fundação, quantidade de títulos ou ano do último troféu.",
    perfectTitle: "Hexa mental",
  },
  games: {
    id: "games",
    slug: "jogos",
    label: "Jogos de videogame",
    eyebrow: "Fliperama noturno",
    tagline: "Clássicos e mundos digitais — ordene pelo ano de lançamento.",
    seoDescription:
      "Ranking às cegas de jogos de videogame. Ordene clássicos e mundos digitais pelo ano de lançamento.",
    perfectTitle: "High score perfeito",
  },
  heroes: {
    id: "heroes",
    slug: "herois",
    label: "Heróis e vilões",
    eyebrow: "Universo dos quadrinhos",
    tagline: "Máscaras e poderes — ordene pela estreia ou pela altura.",
    seoDescription:
      "Ranking às cegas de heróis e vilões. Ordene pela estreia nos quadrinhos ou pela altura, sem ver os dados.",
    perfectTitle: "Liga perfeita",
  },
  elements: {
    id: "elements",
    slug: "tabela-periodica",
    label: "Tabela periódica",
    eyebrow: "Lousa",
    tagline: "Símbolo à vista — número atômico e número de massa ocultos.",
    seoDescription:
      "Ranking às cegas da tabela periódica. Ordene os elementos por número atômico ou número de massa.",
    perfectTitle: "Tabela fechada",
  },
};

export function categoryPath(category: GameCategory): string {
  return `/${CATEGORY_META[category].slug}`;
}

export function categoryFromSlug(slug: string): GameCategory | null {
  for (const id of GAME_CATEGORIES) {
    if (CATEGORY_META[id].slug === slug) {
      return id;
    }
  }
  return null;
}

/** Document title before the root layout template adds the brand. */
export function categoryPageTitle(category: GameCategory): string {
  return `${CATEGORY_META[category].label} às cegas`;
}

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
  if (category === "songs") {
    return ["spotifyStreams", "releaseYear"];
  }
  if (category === "countries") {
    return ["population", "foundingYear"];
  }
  if (category === "bands") {
    return ["formedYear", "longevityYears"];
  }
  if (category === "games") {
    return ["releaseYear"];
  }
  if (category === "heroes") {
    return ["year", "heightCm"];
  }
  if (category === "elements") {
    return ["atomicNumber", "massNumber"];
  }
  return ["foundedYear", "majorTitles", "lastTitleYear"];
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
    if ("origin" in item && typeof item.origin === "string" && item.origin) {
      return item.origin;
    }
    return "Hollywood";
  }
  if (category === "countries" && "region" in item && item.region) {
    return item.region;
  }
  if (category === "bands" && "origin" in item && item.origin) {
    return item.origin;
  }
  if (category === "clubs" && "country" in item && item.country) {
    return item.country;
  }
  if (category === "heroes" && "publisher" in item) {
    return item.publisher;
  }
  if (category === "elements" && "family" in item && item.family) {
    return item.family;
  }
  // Never leak ranking metrics (years, titles, population, streams, etc.) until reveal.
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

function countryEligible(
  pool: CountryItem[],
  criterion: AnyCriterion,
): CountryItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "population") {
      return typeof item.population === "number" && item.population >= 1;
    }
    if (criterion === "foundingYear") {
      return hasValidYear(item.foundingYear);
    }
    return true;
  });
}

function bandEligible(pool: BandItem[], criterion: AnyCriterion): BandItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "formedYear") {
      return hasValidYear(item.formedYear);
    }
    if (criterion === "longevityYears") {
      return (
        typeof item.longevityYears === "number" && item.longevityYears >= 1
      );
    }
    return true;
  });
}

function clubEligible(pool: ClubItem[], criterion: AnyCriterion): ClubItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "foundedYear") {
      return hasValidYear(item.foundedYear);
    }
    if (criterion === "majorTitles") {
      return typeof item.majorTitles === "number" && item.majorTitles >= 1;
    }
    if (criterion === "lastTitleYear") {
      return hasValidYear(item.lastTitleYear);
    }
    return true;
  });
}

function gameEligible(pool: GameItem[], criterion: AnyCriterion): GameItem[] {
  return pool.filter(
    (item) =>
      isPhotoOk(item) &&
      criterion === "releaseYear" &&
      hasValidYear(item.releaseYear),
  );
}

function elementEligible(
  pool: ElementItem[],
  criterion: AnyCriterion,
): ElementItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "atomicNumber") {
      return Number.isInteger(item.atomicNumber) && item.atomicNumber >= 1;
    }
    if (criterion === "massNumber") {
      return Number.isInteger(item.massNumber) && item.massNumber >= 1;
    }
    return false;
  });
}

function heroEligible(pool: HeroItem[], criterion: AnyCriterion): HeroItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "year") {
      return hasValidYear(item.year);
    }
    if (criterion === "heightCm") {
      return typeof item.heightCm === "number" && item.heightCm >= 1;
    }
    return false;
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

export function filterEligible(
  items: CatalogItem[],
  category: GameCategory,
  criterion: AnyCriterion,
  positionFilter: PositionFilter = "ALL",
): CatalogItem[] {
  if (category === "football") {
    return filterFootballPool(
      items as Player[],
      positionFilter,
      criterion as FootballCriterion,
    );
  }
  if (category === "actors" || category === "actresses") {
    return personEligible(items as PersonItem[], criterion);
  }
  if (category === "films") {
    return filmEligible(items as FilmItem[], criterion);
  }
  if (category === "songs") {
    return songEligible(items as SongItem[], criterion, true);
  }
  if (category === "countries") {
    return countryEligible(items as CountryItem[], criterion);
  }
  if (category === "bands") {
    return bandEligible(items as BandItem[], criterion);
  }
  if (category === "games") {
    return gameEligible(items as GameItem[], criterion);
  }
  if (category === "heroes") {
    return heroEligible(items as HeroItem[], criterion);
  }
  if (category === "elements") {
    return elementEligible(items as ElementItem[], criterion);
  }
  return clubEligible(items as ClubItem[], criterion);
}

export function drawForMatch(
  items: CatalogItem[],
  category: GameCategory,
  criterion: AnyCriterion,
  drawCount: number = DEFAULT_SLOT_COUNT,
  positionFilter: PositionFilter = "ALL",
): CatalogItem[] {
  const size = Math.max(1, Math.floor(drawCount));
  if (category === "football") {
    return drawFootballCandidates(
      items as Player[],
      positionFilter,
      criterion as FootballCriterion,
      size,
    );
  }
  const eligible = filterEligible(items, category, criterion, positionFilter);
  if (eligible.length === 0) {
    return [];
  }
  return shuffleFisherYates(eligible).slice(0, Math.min(size, eligible.length));
}

export function emptySlots(count: number = DEFAULT_SLOT_COUNT): Array<CatalogItem | null> {
  return Array.from({ length: Math.max(1, Math.floor(count)) }, () => null);
}

export function isAscendingCriterion(
  category: GameCategory,
  criterion: AnyCriterion,
): boolean {
  if (category === "football") {
    return isFootballAscending(criterion as FootballCriterion);
  }
  return (
    criterion === "birthYear" ||
    criterion === "year" ||
    criterion === "releaseYear" ||
    criterion === "firstFilmYear" ||
    criterion === "foundingYear" ||
    criterion === "formedYear" ||
    criterion === "foundedYear" ||
    criterion === "atomicNumber" ||
    criterion === "massNumber"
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
  if (criterion === "year" && "year" in item) {
    return item.year;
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
  if (criterion === "population" && "population" in item) {
    return item.population;
  }
  if (criterion === "foundingYear" && "foundingYear" in item) {
    return item.foundingYear;
  }
  if (criterion === "formedYear" && "formedYear" in item) {
    return item.formedYear;
  }
  if (criterion === "longevityYears" && "longevityYears" in item) {
    return item.longevityYears;
  }
  if (criterion === "foundedYear" && "foundedYear" in item) {
    return item.foundedYear;
  }
  if (criterion === "majorTitles" && "majorTitles" in item) {
    return item.majorTitles;
  }
  if (criterion === "lastTitleYear" && "lastTitleYear" in item) {
    return item.lastTitleYear;
  }
  if (criterion === "atomicNumber" && "atomicNumber" in item) {
    return item.atomicNumber;
  }
  if (criterion === "massNumber" && "massNumber" in item) {
    return item.massNumber;
  }
  return 0;
}

export function formatCriterionLabel(
  category: GameCategory,
  criterion: AnyCriterion,
): string {
  if (category === "football") {
    return formatFootballCriterionLabel(criterion as FootballCriterion);
  }
  if (category === "games" && criterion === "releaseYear") {
    return "Ano";
  }
  if (category === "heroes" && criterion === "year") {
    return "Ano";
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
  if (criterion === "population") {
    return "População";
  }
  if (criterion === "foundingYear") {
    return "Ano de fundação";
  }
  if (criterion === "formedYear") {
    return "Ano de criação";
  }
  if (criterion === "longevityYears") {
    return "Tempo de duração";
  }
  if (criterion === "foundedYear") {
    return "Ano de fundação";
  }
  if (criterion === "majorTitles") {
    return "Quantidade de títulos";
  }
  if (criterion === "lastTitleYear") {
    return "Ano do último título";
  }
  if (criterion === "atomicNumber") {
    return "Número atômico";
  }
  if (criterion === "massNumber") {
    return "Número de massa";
  }
  return String(criterion);
}

/** Home / category picker — brand-forward, not mode-specific. */
export function homeHeadline(): string {
  return "Escolha o universo";
}

/** Mode/config setup title after a category is chosen. */
export function setupModeHeadline(): string {
  return "Escolha seu desafio";
}

/** In-match header title — criterion-specific Portuguese copy. */
export function matchHeadline(
  category: GameCategory,
  criterion: AnyCriterion,
): string {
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
  if (category === "games" && criterion === "releaseYear") {
    return "Ordene os lançamentos";
  }
  if (category === "heroes" && criterion === "year") {
    return "Ordene as estreias";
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
  if (criterion === "population") {
    return "Ordene a população";
  }
  if (criterion === "foundingYear" || criterion === "foundedYear") {
    return "Ordene a fundação";
  }
  if (criterion === "formedYear") {
    return "Ordene a criação";
  }
  if (criterion === "longevityYears") {
    return "Ordene a duração";
  }
  if (criterion === "majorTitles") {
    return "Ordene os títulos";
  }
  if (criterion === "lastTitleYear") {
    return "Ordene o último título";
  }
  if (criterion === "atomicNumber") {
    return "Ordene pelo número atômico";
  }
  if (criterion === "massNumber") {
    return "Ordene pelo número de massa";
  }
  return "Acerte a ordem";
}

export function formatCriterionObjective(
  category: GameCategory,
  criterion: AnyCriterion,
): string {
  if (category === "football") {
    return formatFootballCriterionObjective(criterion as FootballCriterion);
  }
  if (criterion === "birthYear") {
    return "Ordene do mais velho para o mais novo";
  }
  if (criterion === "year") {
    return "Ordene da estreia mais antiga para a mais recente";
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
  if (criterion === "population") {
    return "Ordene do mais populoso para o menos populoso";
  }
  if (criterion === "foundingYear" || criterion === "foundedYear") {
    return "Ordene do mais antigo para o mais recente";
  }
  if (criterion === "formedYear") {
    return "Ordene da banda mais antiga para a mais recente";
  }
  if (criterion === "longevityYears") {
    return "Ordene da maior para a menor duração";
  }
  if (criterion === "majorTitles") {
    return "Ordene do mais para o menos titulados";
  }
  if (criterion === "lastTitleYear") {
    return "Ordene do título mais recente para o mais antigo";
  }
  if (criterion === "atomicNumber") {
    return "Ordene do menor para o maior número atômico";
  }
  if (criterion === "massNumber") {
    return "Ordene do menor para o maior número de massa";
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
  if (criterion === "year") {
    return `Estreia ${value}`;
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
  if (criterion === "population") {
    if (value >= 1_000_000_000) {
      return `${(value / 1_000_000_000).toFixed(2).replace(".", ",")} bi`;
    }
    if (value >= 1_000_000) {
      return `${Math.round(value / 1_000_000).toLocaleString("pt-BR")} mi`;
    }
    return value.toLocaleString("pt-BR");
  }
  if (criterion === "foundingYear" || criterion === "foundedYear") {
    return `Fund. ${value}`;
  }
  if (criterion === "formedYear") {
    return `Criada em ${value}`;
  }
  if (criterion === "longevityYears") {
    return `${value} anos`;
  }
  if (criterion === "majorTitles") {
    return `${value} títulos`;
  }
  if (criterion === "lastTitleYear") {
    return `Último título ${value}`;
  }
  if (criterion === "atomicNumber") {
    return `Z ${value}`;
  }
  if (criterion === "massNumber") {
    return `A ${value}`;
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
