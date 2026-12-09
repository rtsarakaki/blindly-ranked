import {
  GAME_CATEGORIES,
  photoReadyCount,
  type BandItem,
  type CatalogItem,
  type ClubItem,
  type CountryItem,
  type FilmItem,
  type GameCategory,
  type GameItem,
  type InventionItem,
  type FactItem,
  type RulerItem,
  type OlympianItem,
  type PersonItem,
  type SingerItem,
  type SongItem,
} from "@/lib/catalog";
import type { PlayersDataset } from "@/lib/players";
import type { MathItem } from "@/lib/math";

type ActorsDataset = { actors: PersonItem[] };
type ActressesDataset = { actresses: PersonItem[] };
type FilmsDataset = { films: FilmItem[] };
type SongsDataset = { songs: SongItem[] };
type CountriesDataset = { countries: CountryItem[] };
type BandsDataset = { bands: BandItem[] };
type SingersDataset = { singers: SingerItem[] };
type ClubsDataset = { clubs: ClubItem[] };
type OlympiansDataset = { olympians: OlympianItem[] };
type OlympianWomenDataset = { olympianWomen: OlympianItem[] };
type GamesDataset = { games: GameItem[] };
type InventionsDataset = { inventions: InventionItem[] };
type FactsDataset = { facts: FactItem[] };
type RulersDataset = { rulers: RulerItem[] };
type MathDataset = { problems: MathItem[] };

export type LobbyCounts = Record<GameCategory, number>;

/** One universe. Dynamic import so a category page does not embed the others. */
export async function loadCategory(
  category: GameCategory,
): Promise<CatalogItem[]> {
  switch (category) {
    case "football": {
      const data = (await import("@/public/assets/players/players.json"))
        .default as PlayersDataset;
      return data.players;
    }
    case "actors": {
      const men = (await import("@/public/assets/actors/actors.json"))
        .default as ActorsDataset;
      const women = (await import("@/public/assets/actresses/actresses.json"))
        .default as ActressesDataset;
      return [...(men.actors ?? []), ...(women.actresses ?? [])];
    }
    case "films": {
      const data = (await import("@/public/assets/films/films.json"))
        .default as FilmsDataset;
      return data.films ?? [];
    }
    case "songs": {
      const data = (await import("@/public/assets/songs/songs.json"))
        .default as SongsDataset;
      return data.songs ?? [];
    }
    case "countries": {
      const data = (await import("@/public/assets/countries/countries.json"))
        .default as CountriesDataset;
      return data.countries ?? [];
    }
    case "bands": {
      const data = (await import("@/public/assets/bands/bands.json"))
        .default as BandsDataset;
      return data.bands ?? [];
    }
    case "singers": {
      const data = (await import("@/public/assets/singers/singers.json"))
        .default as SingersDataset;
      return data.singers ?? [];
    }
    case "clubs": {
      const data = (await import("@/public/assets/clubs/clubs.json"))
        .default as ClubsDataset;
      return data.clubs ?? [];
    }
    case "olympians": {
      const men = (await import("@/public/assets/olympians/olympians.json"))
        .default as OlympiansDataset;
      const women = (
        await import("@/public/assets/olympian-women/olympian-women.json")
      ).default as OlympianWomenDataset;
      return [...(men.olympians ?? []), ...(women.olympianWomen ?? [])];
    }
    case "games": {
      const data = (await import("@/public/assets/games/games.json"))
        .default as GamesDataset;
      return data.games ?? [];
    }
    case "heroes": {
      const { HEROES } = await import("@/lib/heroes");
      return HEROES;
    }
    case "elements": {
      const { ELEMENTS } = await import("@/lib/elements");
      return ELEMENTS;
    }
    case "animals": {
      const { ANIMALS } = await import("@/lib/animals");
      return ANIMALS;
    }
    case "inventions": {
      const data = (await import("@/public/assets/inventions/inventions.json"))
        .default as InventionsDataset;
      return data.inventions ?? [];
    }
    case "facts": {
      const data = (await import("@/public/assets/facts/facts.json"))
        .default as FactsDataset;
      return data.facts ?? [];
    }
    case "rulers": {
      const data = (await import("@/public/assets/rulers/rulers.json"))
        .default as RulersDataset;
      return data.rulers ?? [];
    }
    case "math": {
      const data = (await import("@/lib/math-problems.json"))
        .default as MathDataset;
      return data.problems ?? [];
    }
  }
}

/** Lobby only needs how many playable cards each universe has. */
export async function loadLobbyCounts(): Promise<LobbyCounts> {
  const pairs = await Promise.all(
    GAME_CATEGORIES.map(async (id) => {
      const items = await loadCategory(id);
      return [id, photoReadyCount(items)] as const;
    }),
  );
  return Object.fromEntries(pairs) as LobbyCounts;
}
