import type { MetadataRoute } from "next";
import { homeStatement } from "@/lib/catalog";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Blindly Ranked",
    short_name: "Blindly",
    description: homeStatement(),
    start_url: "/",
    scope: "/",
    display: "standalone",
    orientation: "portrait-primary",
    background_color: "#071018",
    theme_color: "#071018",
    lang: "pt-BR",
    categories: ["games", "entertainment"],
    icons: [
      {
        src: "/icons/icon-192.png",
        sizes: "192x192",
        type: "image/png",
        purpose: "any",
      },
      {
        src: "/icons/icon-512.png",
        sizes: "512x512",
        type: "image/png",
        purpose: "any",
      },
      {
        src: "/icons/icon-512-maskable.png",
        sizes: "512x512",
        type: "image/png",
        purpose: "maskable",
      },
    ],
  };
}
