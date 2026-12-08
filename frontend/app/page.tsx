import { RankingGame } from "@/components/RankingGame";
import type {
  BandItem,
  ClubItem,
  CountryItem,
  ElementItem,
  FilmItem,
  GameItem,
  HeroItem,
  PersonItem,
  SongItem,
} from "@/lib/catalog";
import { ELEMENTS } from "@/lib/elements";
import { HEROES } from "@/lib/heroes";
import type { Player, PlayersDataset } from "@/lib/players";
import actorsDataset from "@/public/assets/actors/actors.json";
import actressesDataset from "@/public/assets/actresses/actresses.json";
import bandsDataset from "@/public/assets/bands/bands.json";
import clubsDataset from "@/public/assets/clubs/clubs.json";
import countriesDataset from "@/public/assets/countries/countries.json";
import filmsDataset from "@/public/assets/films/films.json";
import gamesDataset from "@/public/assets/games/games.json";
import playersDataset from "@/public/assets/players/players.json";
import songsDataset from "@/public/assets/songs/songs.json";

type ActorsDataset = { actors: PersonItem[] };
type ActressesDataset = { actresses: PersonItem[] };
type FilmsDataset = { films: FilmItem[] };
type SongsDataset = { songs: SongItem[] };
type CountriesDataset = { countries: CountryItem[] };
type BandsDataset = { bands: BandItem[] };
type ClubsDataset = { clubs: ClubItem[] };
type GamesDataset = { games: GameItem[] };

function loadPools() {
  const players = playersDataset as PlayersDataset;
  const actors = actorsDataset as ActorsDataset;
  const actresses = actressesDataset as ActressesDataset;
  const films = filmsDataset as FilmsDataset;
  const songs = songsDataset as SongsDataset;
  const countries = countriesDataset as CountriesDataset;
  const bands = bandsDataset as BandsDataset;
  const clubs = clubsDataset as ClubsDataset;
  const games = gamesDataset as GamesDataset;

  return {
    football: players.players as Player[],
    actors: actors.actors ?? [],
    actresses: actresses.actresses ?? [],
    films: films.films ?? [],
    songs: songs.songs ?? [],
    countries: countries.countries ?? [],
    bands: bands.bands ?? [],
    clubs: clubs.clubs ?? [],
    games: games.games ?? [],
    heroes: HEROES as HeroItem[],
    elements: ELEMENTS as ElementItem[],
  };
}

export default function Home() {
  const pools = loadPools();
  return <RankingGame pools={pools} />;
}
