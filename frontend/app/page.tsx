import type { Metadata } from "next";
import { RankingGame } from "@/components/RankingGame";
import { loadPools } from "@/lib/load-pools";

export const metadata: Metadata = {
  alternates: { canonical: "/" },
};

export default function Home() {
  const pools = loadPools();
  return <RankingGame pools={pools} />;
}
