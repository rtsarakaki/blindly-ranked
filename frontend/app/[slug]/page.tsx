import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { RankingGame } from "@/components/RankingGame";
import {
  CATEGORY_META,
  GAME_CATEGORIES,
  categoryFromSlug,
  categoryPageTitle,
  categoryPath,
} from "@/lib/catalog";
import { loadCategory } from "@/lib/load-pools";

type CategoryPageProps = {
  params: Promise<{ slug: string }>;
};

export const dynamicParams = false;

export function generateStaticParams(): Array<{ slug: string }> {
  return GAME_CATEGORIES.map((id) => ({
    slug: CATEGORY_META[id].slug,
  }));
}

export async function generateMetadata({
  params,
}: CategoryPageProps): Promise<Metadata> {
  const { slug } = await params;
  const category = categoryFromSlug(slug);
  if (!category) {
    return {};
  }
  const meta = CATEGORY_META[category];
  const title = categoryPageTitle(category);
  return {
    title,
    description: meta.seoDescription,
    alternates: { canonical: categoryPath(category) },
    openGraph: {
      title: `${title} — Blindly Ranked`,
      description: meta.seoDescription,
      url: categoryPath(category),
    },
  };
}

export default async function CategoryPage({ params }: CategoryPageProps) {
  const { slug } = await params;
  const category = categoryFromSlug(slug);
  if (!category) {
    notFound();
  }
  const items = await loadCategory(category);
  return (
    <RankingGame key={category} items={items} initialCategory={category} />
  );
}
