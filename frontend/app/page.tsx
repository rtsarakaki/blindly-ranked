import type { Metadata } from "next";
import { RankingGame } from "@/components/RankingGame";
import { loadLobbyCounts } from "@/lib/load-pools";

export const metadata: Metadata = {
  alternates: { canonical: "/" },
};

export default async function Home() {
  const counts = await loadLobbyCounts();
  return <RankingGame counts={counts} />;
}
