import type { Metadata, Viewport } from "next";
import { DM_Sans, IBM_Plex_Mono } from "next/font/google";
import "./globals.css";

const sans = DM_Sans({
  subsets: ["latin"],
  variable: "--font-sans",
  display: "swap",
  preload: true,
});

const mono = IBM_Plex_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  weight: ["400", "500", "600"],
  display: "swap",
  preload: false,
});

const siteUrl = (
  process.env.NEXT_PUBLIC_SITE_URL || "https://didar-ali.vercel.app"
).replace(/\/+$/, "");

const siteName = "Didar Ali";

const siteTitle = "Didar Ali | AI Engineer, Data Analyst & Python Developer";

const siteDescription =
  "Official portfolio of Didar Ali, Computer Systems Engineering graduate from UET Peshawar. Explore AI/ML engineering, data analytics, Python development, machine learning projects and published research.";

const personSchema = {
  "@context": "https://schema.org",
  "@type": "Person",
  "@id": `${siteUrl}/#person`,
  name: "Didar Ali",
  url: siteUrl,
  image: `${siteUrl}/profile/portrait.png`,
  jobTitle: "AI Engineer, Data Analyst & Python Developer",
  description: siteDescription,
  alumniOf: {
    "@type": "CollegeOrUniversity",
    name: "University of Engineering and Technology, Peshawar",
  },
  knowsAbout: [
    "Artificial Intelligence",
    "Machine Learning",
    "Data Analytics",
    "Python Programming",
    "Deep Learning",
    "Natural Language Processing",
    "Computer Vision",
    "Business Intelligence",
    "Data Engineering",
  ],
  sameAs: [
    "https://www.linkedin.com/in/didar-ali-deed/",
    "https://github.com/didar-ali-deed",
  ],
};

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),

  title: {
    default: siteTitle,
    template: "%s | Didar Ali",
  },

  description: siteDescription,

  applicationName: siteName,
  authors: [{ name: siteName, url: siteUrl }],
  creator: siteName,
  publisher: siteName,

  alternates: {
    canonical: "/",
  },

  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-image-preview": "large",
      "max-snippet": -1,
      "max-video-preview": -1,
    },
  },

  // Image comes from app/opengraph-image.tsx (file-based metadata).
  openGraph: {
    type: "website",
    locale: "en_US",
    url: siteUrl,
    siteName,
    title: siteTitle,
    description: siteDescription,
  },

  twitter: {
    card: "summary_large_image",
    title: siteTitle,
    description: siteDescription,
  },

  // Icons come from app/icon.svg (file-based metadata).
};

// Browser UI colors match --background in globals.css.
export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: [
    { media: "(prefers-color-scheme: dark)", color: "#0a0a0a" },
    { media: "(prefers-color-scheme: light)", color: "#f5f5f5" },
  ],
  colorScheme: "dark light",
};

/*
  Theme script. Dark is the CSS default, so the "light" class is
  the only one that is toggled. A saved choice wins over the
  system preference. ThemeToggle in page.tsx must also toggle
  "light" and store "light" or "dark" under the "theme" key.
*/
const themeScript = `
(function () {
  try {
    var theme = localStorage.getItem("theme");
    var systemDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    var isDark = theme ? theme === "dark" : systemDark;
    var root = document.documentElement;
    root.classList.remove("dark");
    root.classList.toggle("light", !isDark);
    root.style.colorScheme = isDark ? "dark" : "light";
  } catch (error) {
    document.documentElement.classList.remove("light");
  }
})();
`;

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify(personSchema).replace(/</g, "\\u003c"),
          }}
        />
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className={`${sans.variable} ${mono.variable}`}>{children}</body>
    </html>
  );
}
