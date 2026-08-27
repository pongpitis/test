import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { SessionProvider } from "@/contexts/SessionContext";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "John Doe | Software Developer",
  description:
    "Personal portfolio of John Doe, a passionate software developer specializing in React, Next.js, and modern web technologies.",
  keywords: [
    "software developer",
    "web developer",
    "React developer",
    "Next.js",
    "portfolio",
    "john doe",
  ],
  authors: [{ name: "John Doe" }],
  openGraph: {
    title: "John Doe | Software Developer",
    description:
      "Personal portfolio of John Doe, a passionate software developer specializing in React, Next.js, and modern web technologies.",
    type: "website",
    locale: "en_US",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col bg-white text-gray-900 antialiased dark:bg-black dark:text-white">
        <SessionProvider>
          {children}
        </SessionProvider>
      </body>
    </html>
  );
}
