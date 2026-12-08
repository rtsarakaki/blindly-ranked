import type { MetadataRoute } from "next";
import { GAME_CATEGORIES, categoryPath } from "@/lib/catalog";
import { SITE_ORIGIN } from "@/lib/site";

export default function sitemap(): MetadataRoute.Sitemap {
  const paths = [
    "/",
    ...GAME_CATEGORIES.map((id) => categoryPath(id)),
    "/privacidade",
  ];

  return paths.map((path) => ({
    url: path === "/" ? SITE_ORIGIN : `${SITE_ORIGIN}${path}`,
    changeFrequency: path === "/privacidade" ? "yearly" : "weekly",
    priority: path === "/" ? 1 : path === "/privacidade" ? 0.3 : 0.8,
  }));
}
