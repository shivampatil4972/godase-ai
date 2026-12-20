import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "GODASE AI Admin Dashboard | Godase Consultancy Services",
  description:
    "Administrative console for GODASE AI leads, conversations, knowledge documents, FAQs, escalations, and analytics.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
