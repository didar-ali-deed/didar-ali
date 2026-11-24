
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
const siteTitle =
  "Didar Ali | Data Analyst, AI/ML Engineer & Python Developer";

const siteDescription =
  "Didar Ali is a Computer Systems Engineering graduate working across data analytics, applied AI/ML, and Python development. Explore projects in machine learning, NLP, computer vision, data engineering, and backend development.";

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

  keywords: [
    "Didar Ali",
    "Didar Ali Portfolio",
    "Data Analyst",
    "Data Analytics",
    "AI Engineer",
    "AI/ML Engineer",
    "Machine Learning Engineer",
    "Python Developer",
    "Data Engineer",
    "Business Intelligence",
    "Power BI",
    "SQL",
    "Python",
    "FastAPI",
    "Deep Learning",
    "Natural Language Processing",
    "Computer Vision",
    "Pakistan",
  ],

  category: "technology",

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

  openGraph: {
    type: "website",
    locale: "en_US",
    url: siteUrl,
    siteName,
    title: siteTitle,
    description: siteDescription,
    images: [
      {
        url: "/og-image.png",
        width: 1200,
        height: 630,
        alt: "Didar Ali — Data Analyst, AI/ML Engineer and Python Developer",
      },
    ],
  },

  twitter: {
    card: "summary_large_image",
    title: siteTitle,
    description: siteDescription,
    images: ["/og-image.png"],
  },

  icons: {
    icon: [
      { url: "/favicon.ico" },
      { url: "/icon.png", type: "image/png" },
    ],
    apple: "/apple-icon.png",
  },

  manifest: "/manifest.webmanifest",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: [
    { media: "(prefers-color-scheme: dark)", color: "#09090b" },
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
  ],
  colorScheme: "dark light",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `
              (function () {
                try {
                  var theme = localStorage.getItem("theme");
                  var systemDark = window.matchMedia(
                    "(prefers-color-scheme: dark)"
                  ).matches;

                  var isDark = theme
                    ? theme === "dark"
                    : systemDark;

                  document.documentElement.classList.toggle("dark", isDark);
                  document.documentElement.style.colorScheme = isDark
                    ? "dark"
                    : "light";
                } catch (error) {
                  document.documentElement.classList.add("dark");
                }
              })();
            `,
          }}
        />
      </head>

      <body className={`${sans.variable} ${mono.variable}`}>
        {children}
      </body>
    </html>
  );
}
