"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import { 
  ArrowRight, 
  Mail,  
  Sparkles, 
  Fingerprint, 
  TrendingUp, 
  BookOpen, 
  Zap, 
  CheckCircle,
  ShieldCheck
} from "lucide-react";
import { LinkedinIcon, XIcon } from "@/components/icons";
import Link from "next/link";
import { useAuth, SignInButton } from "@clerk/nextjs";

export default function LandingPage() {
  const { isSignedIn, getToken } = useAuth();
  const [loadingStripe, setLoadingStripe] = useState(false);

  const handleUpgrade = async () => {
    if (!isSignedIn) {
      // Prompt sign in
      return;
    }
    setLoadingStripe(true);
    try {
      const token = await getToken();
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/billing/checkout`, {
        method: "POST",
        headers: {
          "Authorization": `Bearer ${token || "mock-token"}`,
          "Content-Type": "application/json"
        }
      });
      if (response.ok) {
        const data = await response.json();
        if (data.url) {
          window.location.href = data.url;
        }
      } else {
        console.error("Failed to initiate checkout");
      }
    } catch (err) {
      console.error("Error creating checkout session", err);
    } finally {
      setLoadingStripe(false);
    }
  };

  const fadeInUp = {
    hidden: { opacity: 0, y: 30 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.6, ease: "easeOut" as const } }
  };

  const staggerContainer = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.15 } }
  };

  return (
    <div className="relative min-h-screen">
      {/* Hero Section */}
      <section className="mx-auto max-w-7xl px-4 pt-20 pb-16 sm:px-6 lg:px-8 text-center relative z-10">
        <motion.div
          initial="hidden"
          animate="visible"
          variants={staggerContainer}
          className="flex flex-col items-center gap-6"
        >
          {/* Badge */}
          <motion.div 
            variants={fadeInUp}
            className="inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-4 py-1.5 text-xs font-semibold text-indigo-300 backdrop-blur-md"
          >
            <Sparkles className="h-3 w-3" />
            <span>Introducing CreatorDNA AI</span>
          </motion.div>

          {/* Heading */}
          <motion.h1 
            variants={fadeInUp}
            className="text-4xl font-extrabold tracking-tight text-white sm:text-6xl max-w-4xl"
          >
            Analyze any creator. <br />
            <span className="bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
              Discover their content DNA.
            </span> <br />
            Generate content that performs.
          </motion.h1>

          {/* Subheading */}
          <motion.p 
            variants={fadeInUp}
            className="text-lg text-gray-400 max-w-2xl"
          >
            GitHub Copilot for Personal Branding. Reverse-engineer writing styles, 
            storytelling frameworks, and hook psychology to scale your organic distribution.
          </motion.p>

          {/* CTAs */}
          <motion.div 
            variants={fadeInUp}
            className="flex flex-col sm:flex-row gap-4 mt-4"
          >
            {isSignedIn ? (
              <Link
                href="/dashboard"
                className="rounded-full bg-gradient-to-r from-indigo-500 to-purple-500 px-8 py-3.5 text-sm font-semibold text-white hover:from-indigo-600 hover:to-purple-600 transition-all duration-200 shadow-lg shadow-indigo-500/25 flex items-center justify-center gap-2 group cursor-pointer"
              >
                Go to Dashboard
                <ArrowRight className="h-4 w-4 group-hover:translate-x-1 transition-transform" />
              </Link>
            ) : (
              <SignInButton mode="modal">
                <button className="rounded-full bg-gradient-to-r from-indigo-500 to-purple-500 px-8 py-3.5 text-sm font-semibold text-white hover:from-indigo-600 hover:to-purple-600 transition-all duration-200 shadow-lg shadow-indigo-500/25 flex items-center justify-center gap-2 group cursor-pointer">
                  Start Analyzing Free
                  <ArrowRight className="h-4 w-4 group-hover:translate-x-1 transition-transform" />
                </button>
              </SignInButton>
            )}
            <Link
              href="#pricing"
              className="rounded-full border border-white/10 bg-white/5 px-8 py-3.5 text-sm font-semibold text-gray-300 hover:bg-white/10 hover:text-white transition-all duration-200"
            >
              View Pricing
            </Link>
          </motion.div>
        </motion.div>
      </section>

      {/* Visual Sandbox Feature Mock */}
      <section className="mx-auto max-w-5xl px-4 pb-24 sm:px-6 lg:px-8 relative z-10">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8 }}
          className="rounded-2xl border border-white/10 bg-black/40 p-6 backdrop-blur-md shadow-2xl relative overflow-hidden"
        >
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500" />
          
          {/* Mock UI Header */}
          <div className="flex items-center justify-between border-b border-white/5 pb-4 mb-6">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-red-500/70" />
              <div className="w-3 h-3 rounded-full bg-yellow-500/70" />
              <div className="w-3 h-3 rounded-full bg-green-500/70" />
            </div>
            <div className="rounded-full bg-white/5 px-4 py-1 text-xs text-gray-400 border border-white/5 font-mono">
              creatordna.ai/dashboard/creator-profile
            </div>
            <div className="w-6" />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="md:col-span-1 border-r border-white/5 pr-6 flex flex-col gap-4">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-full bg-indigo-500/10 border border-indigo-500/30 flex items-center justify-center">
                  <Fingerprint className="h-5 w-5 text-indigo-400" />
                </div>
                <div>
                  <h4 className="font-semibold text-sm text-white">Analysis Hub</h4>
                  <p className="text-xs text-gray-400">Content Ingestion Pipeline</p>
                </div>
              </div>
              
              <div className="bg-white/5 border border-white/5 rounded-xl p-3 text-xs flex flex-col gap-2">
                <span className="text-gray-400 font-medium">Input Profile Link</span>
                <div className="bg-[#030014] border border-white/10 rounded-lg p-2 flex items-center justify-between text-gray-300">
                  <span>linkedin.com/in/justinwelsh</span>
                  <CheckCircle className="h-4 w-4 text-emerald-400" />
                </div>
              </div>

              <div className="flex flex-col gap-2">
                <div className="flex justify-between text-xs">
                  <span className="text-gray-400">Ingested posts</span>
                  <span className="text-indigo-400 font-semibold">500 / 500</span>
                </div>
                <div className="w-full bg-white/5 h-2 rounded-full overflow-hidden">
                  <div className="bg-gradient-to-r from-indigo-500 to-purple-500 h-full w-[100%]" />
                </div>
              </div>
            </div>

            <div className="md:col-span-2 flex flex-col gap-4">
              <div className="flex items-center justify-between">
                <h4 className="font-semibold text-sm text-white">Dynamic Content DNA Score</h4>
                <span className="text-xs bg-indigo-500/10 text-indigo-300 border border-indigo-500/20 px-2 py-0.5 rounded">Calculated</span>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-white/5 border border-white/5 rounded-xl p-4 flex flex-col gap-1">
                  <span className="text-xs text-gray-400">Style Consistency</span>
                  <span className="text-2xl font-bold text-white">94%</span>
                </div>
                <div className="bg-white/5 border border-white/5 rounded-xl p-4 flex flex-col gap-1">
                  <span className="text-xs text-gray-400">Hook Performance</span>
                  <span className="text-2xl font-bold text-white">88%</span>
                </div>
              </div>
              <div className="bg-white/5 border border-white/5 rounded-xl p-4 flex flex-col gap-2 text-xs">
                <span className="text-gray-400 font-medium">Writing DNA Fingerprint</span>
                <p className="text-gray-300 italic">"Highly structured short-form writing. Relies on single-sentence hooks, bulleted comparisons, and actionable value takeaways. Tone is direct, professional, and outcome-oriented."</p>
              </div>
            </div>
          </div>
        </motion.div>
      </section>

      {/* How it Works Section */}
      <section id="features" className="mx-auto max-w-7xl px-4 py-24 sm:px-6 lg:px-8 border-t border-white/5 relative z-10">
        <div className="text-center mb-16">
          <h2 className="text-3xl font-bold text-white sm:text-4xl">How It Works</h2>
          <p className="mt-4 text-gray-400 max-w-2xl mx-auto">Discover the seamless pipeline that turns creator content history into your branding superpower.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {[
            {
              step: "01",
              title: "Paste URL / Handle",
              desc: "Provide any LinkedIn profile, X/Twitter URL, newsletter address, or custom handles. Our system verifies and registers the creator profile.",
              icon: <Mail className="h-6 w-6 text-indigo-400" />
            },
            {
              step: "02",
              title: "Extract Content DNA",
              desc: "The ingestion pipeline parses up to 500 recent posts, calculates metrics (likes, shares, views), and stores format structure mappings.",
              icon: <Fingerprint className="h-6 w-6 text-purple-400" />
            },
            {
              step: "03",
              title: "Generate authoritative copies",
              desc: "(Part 2/3) Clone the structural models, psychological triggers, and hooks to generate original content mirroring the target profile.",
              icon: <Sparkles className="h-6 w-6 text-pink-400" />
            }
          ].map((item, idx) => (
            <motion.div
              key={idx}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: idx * 0.1, duration: 0.5 }}
              className="bg-white/5 border border-white/5 rounded-2xl p-6 relative overflow-hidden flex flex-col gap-4 group hover:border-white/10 transition-colors"
            >
              <div className="absolute top-4 right-6 text-5xl font-extrabold text-white/5 group-hover:text-white/10 transition-colors">
                {item.step}
              </div>
              <div className="h-12 w-12 rounded-xl bg-white/5 border border-white/10 flex items-center justify-center">
                {item.icon}
              </div>
              <h3 className="text-lg font-semibold text-white">{item.title}</h3>
              <p className="text-sm text-gray-400 leading-relaxed">{item.desc}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Pricing Section */}
      <section id="pricing" className="mx-auto max-w-7xl px-4 py-24 sm:px-6 lg:px-8 border-t border-white/5 relative z-10">
        <div className="text-center mb-16">
          <h2 className="text-3xl font-bold text-white sm:text-4xl">Pricing</h2>
          <p className="mt-4 text-gray-400 max-w-2xl mx-auto">Get full access to the CreatorDNA AI platform. Wired to Stripe for secure checkouts.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto">
          {/* Free Tier */}
          <div className="bg-white/5 border border-white/5 rounded-2xl p-8 flex flex-col gap-6">
            <div>
              <h3 className="text-xl font-bold text-white">Starter</h3>
              <p className="text-sm text-gray-400 mt-1">Explore creator profiles and learn their style structure.</p>
            </div>
            <div className="flex items-baseline gap-1">
              <span className="text-4xl font-extrabold text-white">$0</span>
              <span className="text-sm text-gray-400">/ forever</span>
            </div>
            
            <ul className="flex flex-col gap-3 text-sm text-gray-300">
              <li className="flex items-center gap-2">
                <CheckCircle className="h-4 w-4 text-indigo-400 shrink-0" />
                Analyze up to 2 creator profiles
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle className="h-4 w-4 text-indigo-400 shrink-0" />
                Ingest last 50 posts per profile
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle className="h-4 w-4 text-indigo-400 shrink-0" />
                View raw hook metrics
              </li>
            </ul>

            <Link
              href={isSignedIn ? "/dashboard" : "/sign-in"}
              className="mt-auto rounded-full bg-white/5 border border-white/10 px-6 py-3 text-center text-sm font-semibold text-gray-300 hover:bg-white/10 hover:text-white transition-colors cursor-pointer"
            >
              {isSignedIn ? "Go to Dashboard" : "Sign Up Free"}
            </Link>
          </div>

          {/* Premium Tier */}
          <div className="bg-gradient-to-b from-indigo-500/10 to-transparent border-2 border-indigo-500/40 rounded-2xl p-8 flex flex-col gap-6 relative shadow-xl shadow-indigo-500/5">
            <div className="absolute top-4 right-6 bg-indigo-500 text-white text-xs font-semibold px-3 py-1 rounded-full">
              Popular
            </div>
            <div>
              <h3 className="text-xl font-bold text-white">Premium DNA</h3>
              <p className="text-sm text-gray-400 mt-1">Perfect for professional creators, ghostwriters, and founders.</p>
            </div>
            <div className="flex items-baseline gap-1">
              <span className="text-4xl font-extrabold text-white">$29</span>
              <span className="text-sm text-gray-400">/ month</span>
            </div>

            <ul className="flex flex-col gap-3 text-sm text-gray-300">
              <li className="flex items-center gap-2">
                <CheckCircle className="h-4 w-4 text-emerald-400 shrink-0" />
                Unlimited creator profile analysis
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle className="h-4 w-4 text-emerald-400 shrink-0" />
                Ingest up to 500 posts per creator
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle className="h-4 w-4 text-emerald-400 shrink-0" />
                Complete style fingerprints & scoring
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle className="h-4 w-4 text-emerald-400 shrink-0" />
                Hook & Framework generation engine (Part 2/3)
              </li>
            </ul>

            {isSignedIn ? (
              <button
                onClick={handleUpgrade}
                disabled={loadingStripe}
                className="mt-auto rounded-full bg-gradient-to-r from-indigo-500 to-purple-500 px-6 py-3 text-center text-sm font-semibold text-white hover:from-indigo-600 hover:to-purple-600 transition-colors shadow-lg shadow-indigo-500/25 flex items-center justify-center gap-2 disabled:opacity-50 cursor-pointer"
              >
                {loadingStripe ? "Opening Checkout..." : "Upgrade to Premium"}
                <Zap className="h-4 w-4" />
              </button>
            ) : (
              <SignInButton mode="modal">
                <button className="mt-auto rounded-full bg-gradient-to-r from-indigo-500 to-purple-500 px-6 py-3 text-center text-sm font-semibold text-white hover:from-indigo-600 hover:to-purple-600 transition-colors shadow-lg shadow-indigo-500/25 flex items-center justify-center gap-2 cursor-pointer">
                  Sign In to Upgrade
                  <Zap className="h-4 w-4" />
                </button>
              </SignInButton>
            )}
          </div>
        </div>
      </section>
    </div>
  );
}
