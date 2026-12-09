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
import {
  drawMathProblems,
  formatMathAnswer,
  isMathLevel,
  MATH_TIME_FACTOR,
  mathKindLabel,
  mathLevelLabel,
  mathTiersInMix,
  type MathItem,
  type MathLevel,
} from "@/lib/math";

export type GameCategory =
  | "football"
  | "actors"
  | "films"
  | "songs"
  | "countries"
  | "bands"
  | "singers"
  | "clubs"
  | "olympians"
  | "games"
  | "heroes"
  | "elements"
  | "animals"
  | "inventions"
  | "facts"
  | "rulers"
  | "math";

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

/** Fill clock for a match. Math starts at double the usual time, then stretches by difficulty. */
export function fillLimitFor(
  slotCount: SlotCount,
  category: GameCategory,
  criterion: AnyCriterion,
): number {
  const base = FILL_LIMIT_SECONDS[slotCount];
  if (category === "math" && isMathLevel(criterion)) {
    return Math.round(base * MATH_TIME_FACTOR[criterion]);
  }
  return base;
}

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

export type SingerItem = {
  id: string;
  name: string;
  birthYear: number;
  /** Band or duo. Null when the ranked career is solo. */
  group: string | null;
  /** Approximate net worth in millions of USD. Null when unknown. */
  netWorthMillions: number | null;
  /** Solo debut, or the group's debut when `group` is set. */
  debutYear: number | null;
  photo: string;
  photoOk?: boolean;
  wikipediaTitle?: string;
  photoSource?: string | null;
  /** Public origin shown under the name, such as Brasil. */
  origin?: string;
};

export type OlympianItem = {
  id: string;
  name: string;
  /** Discipline shown under the name during play. */
  sport: string;
  /** Country or historical NOC. Not shown on the card. */
  country: string;
  birthYear: number;
  /** Olympic medal total. Hidden until reveal. */
  medalCount: number;
  /** Year of Olympic debut. Hidden until reveal. */
  debutYear: number;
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

export type AnimalGroup =
  | "Mamífero"
  | "Ave"
  | "Réptil"
  | "Anfíbio"
  | "Peixe"
  | "Molusco"
  | "Cnidário"
  | "Crustáceo"
  | "Equinodermo";

export type AnimalItem = {
  id: string;
  name: string;
  /** Field-guide plate number. Visible during play; not a ranking metric. */
  tag: string;
  /** Coarse taxon. Safe to show during play. */
  group: AnimalGroup;
  /** Body mass in kilograms. Hidden until reveal. */
  weightKg: number;
  /** Top speed in kilometers per hour. Hidden until reveal. */
  speedKmh: number;
  /** Typical lifespan in years. Hidden until reveal. */
  lifespanYears: number;
  /** Body length in meters. Hidden until reveal. */
  sizeM: number;
  photo: string;
  photoOk?: boolean;
  photoSource?: string | null;
};

export type FactItem = {
  id: string;
  name: string;
  /** Period label. Shown only when the year is revealed. */
  era: string;
  /**
   * Signed calendar year. Negative is BCE.
   * Hidden until reveal. There is no year 0.
   */
  eventYear: number;
  photo: string;
  photoOk?: boolean;
};

export type RulerItem = {
  id: string;
  name: string;
  /** Realm or office. Shown during play. Not a ranking metric. */
  territory: string;
  /**
   * Signed year of first accession. Negative is BCE.
   * Null when the year is unknown. Hidden until reveal.
   * There is no year 0.
   */
  accessionYear: number | null;
  /** Total years in power. Hidden until reveal. */
  reignYears: number;
  photo: string;
  photoOk?: boolean;
};

export type InventionItem = {
  id: string;
  name: string;
  /** Inventor credit shown under the name. Not a ranking metric. */
  inventor: string;
  /** Year the invention was created. Hidden until reveal. */
  inventionYear: number;
  /**
   * Birth year when there is exactly one inventor and the year is known.
   * Null for teams, co-inventors, and credits without a year.
   * Hidden until reveal.
   */
  birthYear: number | null;
  photo: string;
  photoOk?: boolean;
  wikipediaTitle?: string;
  photoSource?: string | null;
};

export type CatalogItem =
  | Player
  | PersonItem
  | FilmItem
  | SongItem
  | CountryItem
  | BandItem
  | SingerItem
  | ClubItem
  | OlympianItem
  | GameItem
  | HeroItem
  | ElementItem
  | AnimalItem
  | InventionItem
  | FactItem
  | RulerItem
  | MathItem;

export type ActorCriterion = "birthYear" | "heightCm" | "firstFilmYear";
export type ActressCriterion = "birthYear" | "heightCm" | "firstFilmYear";
export type FilmCriterion = "boxOffice" | "releaseYear";
export type SongCriterion = "spotifyStreams" | "releaseYear";
export type CountryCriterion = "population" | "foundingYear";
export type BandCriterion = "formedYear" | "longevityYears";
export type SingerCriterion = "birthYear" | "debutYear" | "netWorthMillions";
export type ClubCriterion = "foundedYear" | "majorTitles" | "lastTitleYear";
export type OlympianCriterion = "medalCount" | "birthYear" | "debutYear";
export type HeroCriterion = "year" | "heightCm";
export type ElementCriterion = "atomicNumber" | "massNumber";
export type AnimalCriterion =
  | "weightKg"
  | "speedKmh"
  | "lifespanYears"
  | "sizeM";
export type InventionCriterion = "inventionYear" | "birthYear";
export type FactCriterion = "eventYear";
export type RulerCriterion = "accessionYear" | "reignYears";

export type AnyCriterion =
  | FootballCriterion
  | ActorCriterion
  | ActressCriterion
  | FilmCriterion
  | SongCriterion
  | CountryCriterion
  | BandCriterion
  | SingerCriterion
  | ClubCriterion
  | OlympianCriterion
  | HeroCriterion
  | ElementCriterion
  | AnimalCriterion
  | InventionCriterion
  | FactCriterion
  | RulerCriterion
  | MathLevel;

/** @deprecated Prefer SlotCount / DEFAULT_SLOT_COUNT — kept as default draw size. */
export const METRIC_DRAW = FOOTBALL_MATCH;
/** @deprecated Prefer SlotCount / DEFAULT_SLOT_COUNT. */
export const METRIC_SLOTS = FOOTBALL_MATCH;

export const GAME_CATEGORIES: readonly GameCategory[] = [
  "football",
  "actors",
  "films",
  "songs",
  "countries",
  "bands",
  "singers",
  "clubs",
  "olympians",
  "games",
  "heroes",
  "elements",
  "animals",
  "inventions",
  "facts",
  "rulers",
  "math",
] as const;

export type CategoryMeta = {
  id: GameCategory;
  /** Public path segment, e.g. `jogadores` → `/jogadores`. */
  slug: string;
  label: string;
  /** Plural noun under the lobby count, such as "jogadores". */
  countLabel: string;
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
    countLabel: "jogadores",
    eyebrow: "Placar às cegas",
    tagline: "Estádio noturno — ordene jogadores sem ver os números.",
    seoDescription:
      "Ranking às cegas de jogadores de futebol. Ordene por gols, partidas, clean sheets ou idade — os números só aparecem na revelação.",
    perfectTitle: "Placar limpo",
  },
  actors: {
    id: "actors",
    slug: "atores",
    label: "Atores e atrizes",
    countLabel: "artistas",
    eyebrow: "Cinema · premiere",
    tagline: "Tapete vermelho — Hollywood e Brasil, idade, altura e estreia.",
    seoDescription:
      "Ranking às cegas de atores e atrizes. Ordene Hollywood e Brasil por idade, altura ou ano de estreia, sem ver os dados.",
    perfectTitle: "Premiere perfeita",
  },
  films: {
    id: "films",
    slug: "filmes",
    label: "Filmes",
    countLabel: "filmes",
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
    countLabel: "músicas",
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
    countLabel: "países",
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
    countLabel: "bandas",
    eyebrow: "Backstage âmbar",
    tagline: "Amplificadores no escuro — formação e longevidade.",
    seoDescription:
      "Ranking às cegas de bandas. Ordene por ano de formação ou tempo de duração, sem ver as datas.",
    perfectTitle: "Setlist perfeita",
  },
  singers: {
    id: "singers",
    slug: "cantores",
    label: "Cantores e cantoras",
    countLabel: "cantores",
    eyebrow: "Holofote",
    tagline: "Microfone no escuro — idade, estreia e fortuna.",
    seoDescription:
      "Ranking às cegas de cantores e cantoras. Ordene por idade, ano de estreia ou fortuna, sem ver os números.",
    perfectTitle: "Bis perfeito",
  },
  clubs: {
    id: "clubs",
    slug: "times",
    label: "Times de futebol",
    countLabel: "times",
    eyebrow: "Arquibancada",
    tagline: "Crestes e taças — fundação, títulos e último troféu.",
    seoDescription:
      "Ranking às cegas de times de futebol. Ordene por fundação, quantidade de títulos ou ano do último troféu.",
    perfectTitle: "Hexa mental",
  },
  olympians: {
    id: "olympians",
    slug: "atletas-olimpicos",
    label: "Atletas olímpicos",
    countLabel: "atletas",
    eyebrow: "Pódio",
    tagline: "Pista apagada — medalhas, nascimento e estreia olímpica.",
    seoDescription:
      "Ranking às cegas de atletas olímpicos, homens e mulheres no mesmo pódio. Ordene por medalhas, ano de nascimento ou estreia, sem ver os números.",
    perfectTitle: "Pódio perfeito",
  },
  games: {
    id: "games",
    slug: "jogos",
    label: "Jogos de videogame",
    countLabel: "jogos",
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
    countLabel: "heróis",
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
    countLabel: "elementos",
    eyebrow: "Lousa",
    tagline: "Símbolo à vista — número atômico e número de massa ocultos.",
    seoDescription:
      "Ranking às cegas da tabela periódica. Ordene os elementos por número atômico ou número de massa.",
    perfectTitle: "Tabela fechada",
  },
  animals: {
    id: "animals",
    slug: "animais",
    label: "Animais",
    countLabel: "espécies",
    eyebrow: "Caderno de campo",
    tagline: "Ficha de espécie — peso, velocidade, vida e tamanho ocultos.",
    seoDescription:
      "Ranking às cegas de animais. Ordene espécies por peso, velocidade, longevidade ou tamanho, sem ver os números.",
    perfectTitle: "Ficha fechada",
  },
  inventions: {
    id: "inventions",
    slug: "invencoes",
    label: "Invenções",
    countLabel: "invenções",
    eyebrow: "Oficina",
    tagline: "Ficha de patente — criação da máquina e nascimento do inventor.",
    seoDescription:
      "Ranking às cegas de invenções. Ordene pelo ano de criação ou, quando há um só inventor com data, pelo ano de nascimento.",
    perfectTitle: "Patente perfeita",
  },
  facts: {
    id: "facts",
    slug: "fatos-historicos",
    label: "Fatos históricos",
    countLabel: "fatos",
    eyebrow: "Crônica",
    tagline: "Arquivo às cegas — o ano do fato só aparece no carimbo final.",
    seoDescription:
      "Ranking às cegas de fatos históricos. Ordene acontecimentos do mais antigo para o mais recente, sem ver o ano.",
    perfectTitle: "Crônica fechada",
  },
  rulers: {
    id: "rulers",
    slug: "governantes",
    label: "Governantes",
    countLabel: "governantes",
    eyebrow: "Sala do trono",
    tagline: "Corte às cegas — o território fica à vista; posse e duração, só no selo.",
    seoDescription:
      "Ranking às cegas de governantes. Ordene pela primeira posse ou pelo tempo total no poder, sem ver os números.",
    perfectTitle: "Selo perfeito",
  },
  math: {
    id: "math",
    slug: "matematica",
    label: "Matemática",
    countLabel: "contas",
    eyebrow: "Lousa",
    tagline: "Giz no quadro — ordene as contas pelo resultado, sem ver o número.",
    seoDescription:
      "Ranking às cegas de matemática. Resolva contas, equações e potências e ordene do menor resultado para o maior. Fácil, médio e difícil mudam o tempo e a mistura da prova.",
    perfectTitle: "Prova nota dez",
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
  if (category === "actors") {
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
  if (category === "singers") {
    return ["birthYear", "debutYear", "netWorthMillions"];
  }
  if (category === "olympians") {
    return ["medalCount", "birthYear", "debutYear"];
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
  if (category === "animals") {
    return ["weightKg", "speedKmh", "lifespanYears", "sizeM"];
  }
  if (category === "inventions") {
    return ["inventionYear", "birthYear"];
  }
  if (category === "facts") {
    return ["eventYear"];
  }
  if (category === "rulers") {
    return ["accessionYear", "reignYears"];
  }
  if (category === "math") {
    return ["easy", "medium", "hard"];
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
  if (category === "actors") {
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
  if (category === "singers") {
    if ("group" in item && typeof item.group === "string" && item.group) {
      return item.group;
    }
    if ("origin" in item && typeof item.origin === "string" && item.origin) {
      return item.origin;
    }
    return null;
  }
  if (category === "clubs" && "country" in item && item.country) {
    return item.country;
  }
  if (category === "olympians" && "sport" in item && item.sport) {
    return item.sport;
  }
  if (category === "heroes" && "publisher" in item) {
    return item.publisher;
  }
  if (category === "elements" && "family" in item && item.family) {
    return item.family;
  }
  if (category === "animals" && "group" in item && item.group) {
    return item.group;
  }
  if (category === "inventions" && "inventor" in item && item.inventor) {
    return item.inventor;
  }
  if (category === "facts") {
    return null;
  }
  if (category === "rulers" && "territory" in item && item.territory) {
    return item.territory;
  }
  if (
    category === "math" &&
    "kind" in item &&
    (item.kind === "expression" ||
      item.kind === "equation" ||
      item.kind === "power")
  ) {
    return mathKindLabel(item.kind);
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

function singerEligible(
  pool: SingerItem[],
  criterion: AnyCriterion,
): SingerItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "birthYear") {
      return hasValidYear(item.birthYear);
    }
    if (criterion === "debutYear") {
      return hasValidYear(item.debutYear);
    }
    if (criterion === "netWorthMillions") {
      return (
        typeof item.netWorthMillions === "number" && item.netWorthMillions >= 1
      );
    }
    return false;
  });
}

function olympianEligible(
  pool: OlympianItem[],
  criterion: AnyCriterion,
): OlympianItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "medalCount") {
      return Number.isFinite(item.medalCount) && item.medalCount >= 0;
    }
    if (criterion === "birthYear") {
      return hasValidYear(item.birthYear);
    }
    if (criterion === "debutYear") {
      return hasValidYear(item.debutYear);
    }
    return false;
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

function animalEligible(
  pool: AnimalItem[],
  criterion: AnyCriterion,
): AnimalItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "weightKg") {
      return item.weightKg > 0;
    }
    if (criterion === "speedKmh") {
      return item.speedKmh > 0;
    }
    if (criterion === "lifespanYears") {
      return item.lifespanYears > 0;
    }
    if (criterion === "sizeM") {
      return item.sizeM > 0;
    }
    return false;
  });
}

function hasHistoricalYear(value: number | null | undefined): boolean {
  return typeof value === "number" && Number.isInteger(value) && value !== 0;
}

function factEligible(pool: FactItem[], criterion: AnyCriterion): FactItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "eventYear") {
      return hasHistoricalYear(item.eventYear);
    }
    return false;
  });
}

function rulerEligible(pool: RulerItem[], criterion: AnyCriterion): RulerItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "accessionYear") {
      return hasHistoricalYear(item.accessionYear);
    }
    if (criterion === "reignYears") {
      return Number.isInteger(item.reignYears) && item.reignYears >= 1;
    }
    return false;
  });
}

function inventionEligible(
  pool: InventionItem[],
  criterion: AnyCriterion,
): InventionItem[] {
  return pool.filter((item) => {
    if (!isPhotoOk(item)) {
      return false;
    }
    if (criterion === "inventionYear") {
      return hasValidYear(item.inventionYear);
    }
    if (criterion === "birthYear") {
      return hasValidYear(item.birthYear);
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
  if (category === "actors") {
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
  if (category === "singers") {
    return singerEligible(items as SingerItem[], criterion);
  }
  if (category === "olympians") {
    return olympianEligible(items as OlympianItem[], criterion);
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
  if (category === "animals") {
    return animalEligible(items as AnimalItem[], criterion);
  }
  if (category === "inventions") {
    return inventionEligible(items as InventionItem[], criterion);
  }
  if (category === "facts") {
    return factEligible(items as FactItem[], criterion);
  }
  if (category === "rulers") {
    return rulerEligible(items as RulerItem[], criterion);
  }
  if (category === "math") {
    const mode = isMathLevel(criterion) ? criterion : "easy";
    const tiers = new Set(mathTiersInMix(mode));
    return (items as MathItem[]).filter(
      (item) => item.photoOk !== false && tiers.has(item.tier),
    );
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
  if (category === "math" && isMathLevel(criterion)) {
    return drawMathProblems(eligible as MathItem[], criterion, size);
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
  if (category === "math") {
    return true;
  }
  return (
    criterion === "birthYear" ||
    criterion === "year" ||
    criterion === "releaseYear" ||
    criterion === "firstFilmYear" ||
    criterion === "foundingYear" ||
    criterion === "formedYear" ||
    criterion === "debutYear" ||
    criterion === "foundedYear" ||
    criterion === "atomicNumber" ||
    criterion === "massNumber" ||
    criterion === "inventionYear" ||
    criterion === "eventYear" ||
    criterion === "accessionYear"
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
  if (category === "math" && "answer" in item && typeof item.answer === "number") {
    return item.answer;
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
  if (criterion === "debutYear" && "debutYear" in item) {
    return item.debutYear ?? 0;
  }
  if (criterion === "medalCount" && "medalCount" in item) {
    return item.medalCount;
  }
  if (criterion === "netWorthMillions" && "netWorthMillions" in item) {
    return item.netWorthMillions ?? 0;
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
  if (criterion === "weightKg" && "weightKg" in item) {
    return item.weightKg;
  }
  if (criterion === "speedKmh" && "speedKmh" in item) {
    return item.speedKmh;
  }
  if (criterion === "lifespanYears" && "lifespanYears" in item) {
    return item.lifespanYears;
  }
  if (criterion === "sizeM" && "sizeM" in item) {
    return item.sizeM;
  }
  if (criterion === "inventionYear" && "inventionYear" in item) {
    return item.inventionYear;
  }
  if (
    criterion === "eventYear" &&
    "eventYear" in item &&
    typeof item.eventYear === "number"
  ) {
    return item.eventYear;
  }
  if (
    criterion === "accessionYear" &&
    "accessionYear" in item &&
    typeof item.accessionYear === "number"
  ) {
    return item.accessionYear;
  }
  if (
    criterion === "reignYears" &&
    "reignYears" in item &&
    typeof item.reignYears === "number"
  ) {
    return item.reignYears;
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
  if (category === "math" && isMathLevel(criterion)) {
    return mathLevelLabel(criterion);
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
  if (category === "olympians" && criterion === "debutYear") {
    return "Estreia olímpica";
  }
  if (criterion === "debutYear") {
    return "Ano de estreia";
  }
  if (criterion === "medalCount") {
    return "Medalhas";
  }
  if (criterion === "netWorthMillions") {
    return "Fortuna";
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
  if (criterion === "weightKg") {
    return "Peso";
  }
  if (criterion === "speedKmh") {
    return "Velocidade";
  }
  if (criterion === "lifespanYears") {
    return "Longevidade";
  }
  if (criterion === "sizeM") {
    return "Tamanho";
  }
  if (criterion === "inventionYear") {
    return "Ano de criação";
  }
  if (criterion === "eventYear") {
    return "Ano";
  }
  if (criterion === "accessionYear") {
    return "Primeira posse";
  }
  if (criterion === "reignYears") {
    return "Tempo total";
  }
  return String(criterion);
}

/** Home / category picker — brand-forward, not mode-specific. */
export function homeHeadline(): string {
  return "Escolha o universo";
}

/** Lobby line under the headline. Also the home meta description. */
export function homeStatement(): string {
  return "Ranking às cegas: escolha um universo, ordene sem ver os números e revele o placar só no fim.";
}

/** Mode/config setup title after a category is chosen. */
export function setupModeHeadline(): string {
  return "Escolha seu desafio";
}

/** In-match header — the question for whoever belongs at the top. */
export function matchHeadline(
  category: GameCategory,
  criterion: AnyCriterion,
): string {
  if (category === "math") {
    return "Qual tem o menor resultado?";
  }
  if (category === "football") {
    if (criterion === "goals") {
      return "Quem fez mais gols?";
    }
    if (criterion === "appearances") {
      return "Quem jogou mais?";
    }
    if (criterion === "cleanSheets") {
      return "Quem tem mais jogos sem tomar gol?";
    }
    return "Quem é mais velho?";
  }
  if (category === "films") {
    if (criterion === "boxOffice") {
      return "Qual arrecadou mais?";
    }
    return "Qual é mais antigo?";
  }
  if (category === "songs") {
    if (criterion === "spotifyStreams") {
      return "Qual foi mais ouvida?";
    }
    return "Qual é mais antiga?";
  }
  if (category === "games") {
    return "Qual é mais antigo?";
  }
  if (category === "countries") {
    if (criterion === "population") {
      return "Qual tem mais gente?";
    }
    return "Qual é mais antigo?";
  }
  if (category === "bands") {
    if (criterion === "formedYear") {
      return "Qual é mais antiga?";
    }
    return "Qual durou mais?";
  }
  if (category === "clubs") {
    if (criterion === "majorTitles") {
      return "Qual tem mais títulos?";
    }
    if (criterion === "lastTitleYear") {
      return "Quem foi campeão mais recentemente?";
    }
    return "Qual é mais antigo?";
  }
  if (category === "elements") {
    if (criterion === "atomicNumber") {
      return "Qual tem menos prótons?";
    }
    return "Qual tem menos massa?";
  }
  if (category === "animals") {
    if (criterion === "weightKg") {
      return "Quem pesa mais?";
    }
    if (criterion === "speedKmh") {
      return "Quem é mais rápido?";
    }
    if (criterion === "lifespanYears") {
      return "Quem vive mais?";
    }
    return "Quem é maior?";
  }
  if (category === "inventions") {
    if (criterion === "inventionYear") {
      return "Qual é mais antiga?";
    }
    return "Quem é mais velho?";
  }
  if (category === "facts") {
    return "Qual aconteceu antes?";
  }
  if (category === "rulers") {
    if (criterion === "reignYears") {
      return "Quem governou mais tempo?";
    }
    return "Quem assumiu antes?";
  }
  if (category === "heroes" && criterion === "year") {
    return "Quem estreou antes?";
  }
  if (category === "olympians" && criterion === "medalCount") {
    return "Quem ganhou mais medalhas?";
  }
  if (criterion === "heightCm") {
    return "Quem é mais alto?";
  }
  if (criterion === "netWorthMillions") {
    return "Quem é mais rico?";
  }
  if (criterion === "birthYear") {
    return "Quem é mais velho?";
  }
  if (criterion === "firstFilmYear" || criterion === "debutYear") {
    return "Quem estreou antes?";
  }
  return "Quem fica na frente?";
}

export function formatCriterionObjective(
  category: GameCategory,
  criterion: AnyCriterion,
): string {
  if (category === "football") {
    return formatFootballCriterionObjective(criterion as FootballCriterion);
  }
  if (category === "math") {
    return "Ordene do menor resultado para o maior";
  }
  if (category === "inventions" && criterion === "inventionYear") {
    return "Ordene da invenção mais antiga para a mais recente";
  }
  if (category === "inventions" && criterion === "birthYear") {
    return "Ordene do inventor mais velho para o mais novo";
  }
  if (category === "facts" && criterion === "eventYear") {
    return "Ordene do acontecimento mais antigo para o mais recente";
  }
  if (category === "rulers" && criterion === "accessionYear") {
    return "Ordene de quem assumiu antes para quem assumiu depois";
  }
  if (category === "rulers" && criterion === "reignYears") {
    return "Ordene de quem governou mais tempo para quem governou menos";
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
  if (criterion === "firstFilmYear" || criterion === "debutYear") {
    return "Ordene de quem estreou antes para quem estreou depois";
  }
  if (criterion === "medalCount") {
    return "Ordene de quem tem mais medalhas para quem tem menos";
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
  if (criterion === "netWorthMillions") {
    return "Ordene da maior para a menor fortuna";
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
  if (criterion === "weightKg") {
    return "Ordene do mais pesado para o mais leve";
  }
  if (criterion === "speedKmh") {
    return "Ordene do mais rápido para o mais lento";
  }
  if (criterion === "lifespanYears") {
    return "Ordene de quem vive mais para quem vive menos";
  }
  if (criterion === "sizeM") {
    return "Ordene do maior para o menor";
  }
  return "";
}

function formatAnimalQuantity(value: number, digits: number): string {
  return value.toLocaleString("pt-BR", {
    maximumFractionDigits: digits,
    minimumFractionDigits: 0,
  });
}

/** Chronicle stamp. Negative years are BCE; there is no year 0. */
export function formatHistoricalYear(year: number): string {
  const digits = String(Math.abs(year));
  if (year < 0) {
    return `${digits} a.C.`;
  }
  return `${digits} d.C.`;
}

export function formatMetricValue(
  item: CatalogItem,
  category: GameCategory,
  criterion: AnyCriterion,
): string {
  if (category === "football") {
    return formatFootballCriterionValue(item as Player, criterion as FootballCriterion);
  }
  if (
    category === "math" &&
    "answer" in item &&
    "kind" in item &&
    typeof item.answer === "number"
  ) {
    return formatMathAnswer(item as MathItem);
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
  if (criterion === "firstFilmYear" || criterion === "debutYear") {
    return `Estreia ${value}`;
  }
  if (criterion === "medalCount") {
    return value === 1 ? "1 medalha" : `${value} medalhas`;
  }
  if (criterion === "netWorthMillions") {
    return `US$ ${value} mi`;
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
  if (criterion === "weightKg") {
    return `${formatAnimalQuantity(value, 3)} kg`;
  }
  if (criterion === "speedKmh") {
    return `${formatAnimalQuantity(value, 2)} km/h`;
  }
  if (criterion === "lifespanYears") {
    return value === 1 ? "1 ano" : `${formatAnimalQuantity(value, 0)} anos`;
  }
  if (criterion === "sizeM") {
    return `${formatAnimalQuantity(value, 2)} m`;
  }
  if (criterion === "inventionYear") {
    return `Criada em ${value}`;
  }
  if (criterion === "eventYear") {
    const stamp = formatHistoricalYear(value);
    if ("era" in item && typeof item.era === "string" && item.era) {
      return `${stamp} · ${item.era}`;
    }
    return stamp;
  }
  if (criterion === "accessionYear") {
    return `Posse ${formatHistoricalYear(value)}`;
  }
  if (criterion === "reignYears") {
    return value === 1 ? "1 ano" : `${value} anos`;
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
