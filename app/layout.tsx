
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
  process.env.NEXT_PUBLIC_SITE_URL ||
  "https://didar-ali.vercel.app"
).replace(/\/+$/, "");

const siteName = "Didar Ali";

const siteTitle =
  "Didar Ali | AI Engineer, Data Analyst & Python Developer";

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
        alt: "Didar Ali - AI Engineer, Data Analyst and Python Developer",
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
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify(personSchema).replace(/</g, "\\u003c"),
          }}
        />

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
