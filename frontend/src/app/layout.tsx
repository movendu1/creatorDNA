import type { Metadata } from "next";
import "./globals.css";
import { ClerkProvider } from "@clerk/nextjs";
import Header from "@/components/Header";

export const metadata: Metadata = {
  title: "CreatorDNA AI — Analyze Creator DNA & Generate Viral Content",
  description: "Reverse-engineer content strategy, writing style, psychological triggers, and storytelling frameworks of top creators. Generate original content matching their DNA.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <ClerkProvider
      appearance={{
        variables: {
          colorPrimary: "#6366f1",
        },
      }}
    >
      <html lang="en" className="h-full dark">
        <body className="min-h-full flex flex-col bg-[#030014] text-gray-100 overflow-x-hidden antialiased font-sans">
          {/* Ambient Background Glows */}
          <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full max-w-7xl h-[500px] pointer-events-none select-none z-0">
            <div className="absolute top-[-10%] left-[20%] w-[350px] h-[350px] rounded-full bg-indigo-600/10 blur-[120px]" />
            <div className="absolute top-[5%] right-[20%] w-[350px] h-[350px] rounded-full bg-purple-600/10 blur-[120px]" />
          </div>

          <Header />

          <main className="flex-grow flex flex-col relative z-10">
            {children}
          </main>

          <footer className="border-t border-white/5 bg-[#030014]/40 py-8 text-center text-xs text-gray-500 relative z-10">
            <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4">
              <p>© {new Date().getFullYear()} CreatorDNA AI. All rights reserved.</p>
              <div className="flex gap-4">
                <a href="#" className="hover:underline">Privacy Policy</a>
                <a href="#" className="hover:underline">Terms of Service</a>
              </div>
            </div>
          </footer>
        </body>
      </html>
    </ClerkProvider>
  );
}
