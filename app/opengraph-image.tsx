import { ImageResponse } from "next/og";

export const runtime = "edge";
export const alt =
  "Didar Ali — Data Analyst, AI/ML Engineer, and Python Developer";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default function Image() {
  return new ImageResponse(
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        padding: "76px",
        background: "#0B0F14",
        color: "#F8FAFC",
        fontFamily: "sans-serif",
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 18,
          color: "#0069e9",
          fontSize: 28,
          letterSpacing: 4,
        }}
      >
        DA <span style={{ color: "#94A3B8", letterSpacing: 1 }}>PORTFOLIO</span>
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
        <div style={{ fontSize: 76, fontWeight: 700, letterSpacing: -4 }}>
          Didar Ali
        </div>
        <div style={{ fontSize: 32, color: "#CBD5E1" }}>
          Data Analysis · AI/ML Engineering · Python Development
        </div>
      </div>
      <div style={{ fontSize: 24, color: "#94A3B8" }}>
        Analytics, machine learning, and Python software built for practical
        use.
      </div>
    </div>,
    { ...size },
  );
}
