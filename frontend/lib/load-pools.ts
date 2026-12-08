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
  type PersonItem,
  type SongItem,
} from "@/lib/catalog";
import type { PlayersDataset } from "@/lib/players";

type ActorsDataset = { actors: PersonItem[] };
type ActressesDataset = { actresses: PersonItem[] };
type FilmsDataset = { films: FilmItem[] };
type SongsDataset = { songs: SongItem[] };
type CountriesDataset = { countries: CountryItem[] };
type BandsDataset = { bands: BandItem[] };
type ClubsDataset = { clubs: ClubItem[] };
type GamesDataset = { games: GameItem[] };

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
      const data = (await import("@/public/assets/actors/actors.json"))
        .default as ActorsDataset;
      return data.actors ?? [];
    }
    case "actresses": {
      const data = (await import("@/public/assets/actresses/actresses.json"))
        .default as ActressesDataset;
      return data.actresses ?? [];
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
    case "clubs": {
      const data = (await import("@/public/assets/clubs/clubs.json"))
        .default as ClubsDataset;
      return data.clubs ?? [];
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
