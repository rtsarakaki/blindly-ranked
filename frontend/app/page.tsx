import type { Metadata } from "next";
import { RankingGame } from "@/components/RankingGame";
import { homeStatement } from "@/lib/catalog";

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

export default function Home() {
  return <RankingGame />;
}
