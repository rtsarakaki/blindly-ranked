import { RankingGame } from "@/components/RankingGame";
import type {
  FilmItem,
  PersonItem,
  SongItem,
} from "@/lib/catalog";
import type { Player, PlayersDataset } from "@/lib/players";
import { readFile } from "fs/promises";
import path from "path";

async function readJson<T>(...segments: string[]): Promise<T> {
  const filePath = path.join(process.cwd(), "public", "assets", ...segments);
  const raw = await readFile(filePath, "utf8");
  return JSON.parse(raw) as T;
}

type ActorsDataset = { actors: PersonItem[] };
type ActressesDataset = { actresses: PersonItem[] };
type FilmsDataset = { films: FilmItem[] };
type SongsDataset = { songs: SongItem[] };

async function loadPools() {
  const [players, actors, actresses, films, songs] = await Promise.all([
    readJson<PlayersDataset>("players", "players.json"),
    readJson<ActorsDataset>("actors", "actors.json").catch(() => ({
      actors: [] as PersonItem[],
    })),
    readJson<ActressesDataset>("actresses", "actresses.json").catch(() => ({
      actresses: [] as PersonItem[],
    })),
    readJson<FilmsDataset>("films", "films.json").catch(() => ({
      films: [] as FilmItem[],
    })),
    readJson<SongsDataset>("songs", "songs.json").catch(() => ({
      songs: [] as SongItem[],
    })),
  ]);

  return {
    football: players.players as Player[],
    actors: actors.actors,
    actresses: actresses.actresses,
    films: films.films,
    songs: songs.songs,
  };
}

export default async function Home() {
  const pools = await loadPools();
  return <RankingGame pools={pools} />;
}
