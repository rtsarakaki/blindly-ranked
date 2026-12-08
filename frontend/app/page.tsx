import type { Metadata } from "next";
import { RankingGame } from "@/components/RankingGame";
import { homeStatement } from "@/lib/catalog";
import { loadLobbyCounts } from "@/lib/load-pools";

const statement = homeStatement();

export const metadata: Metadata = {
  description: statement,
  alternates: { canonical: "/" },
  openGraph: {
    title: "Blindly Ranked",
    description: statement,
    url: "/",
  },
};

export default async function Home() {
  const counts = await loadLobbyCounts();
  return <RankingGame counts={counts} />;
}
