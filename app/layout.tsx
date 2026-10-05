import type { Metadata } from "next";
import { DM_Sans, IBM_Plex_Mono } from "next/font/google";
import "./globals.css";

const sans = DM_Sans({ subsets: ["latin"], variable: "--font-sans" });
const mono = IBM_Plex_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  weight: ["400", "500", "600"],
});

export const metadata: Metadata = {
  title: "Didar Ali — Data Analyst, AI/ML Engineer & Python Developer",
  description:
    "Portfolio of Didar Ali, working across data analysis, AI/ML engineering, and Python development: analytics, machine learning, APIs, computer vision, NLP, and backend systems.",
  keywords: [
    "Didar Ali",
    "Data Analyst",
    "Data Analysis",
    "AI/ML Engineer",
    "Python Developer",
    "Machine Learning",
    "FastAPI",
    "Pakistan",
  ],
  authors: [{ name: "Didar Ali" }],
  metadataBase: new URL(
    process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000",
  ),
  openGraph: {
    title: "Didar Ali — Data Analyst, AI/ML Engineer & Python Developer",
    description:
      "Data analysis, applied machine learning, and Python software engineering.",
    type: "website",
    siteName: "Didar Ali Portfolio",
  },
  twitter: {
    card: "summary_large_image",
    title: "Didar Ali — Data Analyst, AI/ML Engineer & Python Developer",
    description:
      "Portfolio of Didar Ali — data analysis, AI/ML engineering, and Python development.",
  },
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html:
              "try{document.documentElement.classList.toggle('dark',localStorage.getItem('theme')!=='light')}catch{}",
          }}
        />
      </head>
      <body className={`${sans.variable} ${mono.variable}`}>{children}</body>
    </html>
  );
}
