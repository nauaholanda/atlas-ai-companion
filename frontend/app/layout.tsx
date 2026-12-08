import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "Atlas",
};

export default function RootLayout({
  children,
  subtitle,
}: {
  children: ReactNode;
  subtitle: ReactNode;
}) {
  return (
    <html lang="en">
      <body className="flex min-h-svh flex-col p-4">
        <header className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
          <div className="flex min-w-0 flex-wrap items-baseline gap-x-2">
            <span className="text-2xl font-bold">ATLAS.</span>
            <span className="text-sm text-foreground/80 uppercase empty:hidden">
              {subtitle}
            </span>
          </div>
          <p className="ml-auto text-right text-sm text-foreground/80">
            EXPLORE - PLAN - LIVE
          </p>
        </header>
        <main className="flex flex-1 flex-col pt-2">{children}</main>
      </body>
    </html>
  );
}
