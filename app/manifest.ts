import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
 return {
  id: "/",
  name: "Didar Ali | AI Engineer, Data Analyst & Python Developer",
  short_name: "Didar Ali",
  description:
   "Portfolio of Didar Ali: AI/ML engineering, data analytics, Python development and published research.",
  start_url: "/",
  scope: "/",
  display: "standalone",
  background_color: "#09090b",
  theme_color: "#09090b",
  lang: "en",
  categories: ["portfolio", "technology"],
  icons: [
   {
    src: "/icon.svg",
    sizes: "any",
    type: "image/svg+xml",
    purpose: "any",
   },
  ],
 };
}
