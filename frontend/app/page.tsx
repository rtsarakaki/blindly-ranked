import { RankingGame } from "@/components/RankingGame";
import type {
  FilmItem,
  PersonItem,
  SongItem,
} from "@/lib/catalog";
import type { Player, PlayersDataset } from "@/lib/players";
import actorsDataset from "@/public/assets/actors/actors.json";
import actressesDataset from "@/public/assets/actresses/actresses.json";
import filmsDataset from "@/public/assets/films/films.json";
import playersDataset from "@/public/assets/players/players.json";
import songsDataset from "@/public/assets/songs/songs.json";

type ActorsDataset = { actors: PersonItem[] };
type ActressesDataset = { actresses: PersonItem[] };
type FilmsDataset = { films: FilmItem[] };
type SongsDataset = { songs: SongItem[] };

function loadPools() {
  const players = playersDataset as PlayersDataset;
  const actors = actorsDataset as ActorsDataset;
  const actresses = actressesDataset as ActressesDataset;
  const films = filmsDataset as FilmsDataset;
  const songs = songsDataset as SongsDataset;

  return {
    football: players.players as Player[],
    actors: actors.actors ?? [],
    actresses: actresses.actresses ?? [],
    films: films.films ?? [],
    songs: songs.songs ?? [],
  };
}

export default function Home() {
  const pools = loadPools();
  return <RankingGame pools={pools} />;
}
