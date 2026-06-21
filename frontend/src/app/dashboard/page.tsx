"use client";

import React, { useState, useEffect } from "react";
import { useAuth } from "@clerk/nextjs";
import { 
  Plus, 
  Mail, 
  Search, 
  ArrowRight, 
  Sparkles,
  CheckCircle,
  AlertTriangle,
  Loader2,
  Lock
} from "lucide-react";
import { LinkedinIcon, XIcon } from "@/components/icons";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";

interface Creator {
  id: string;
  user_id: string;
  platform: string;
  handle: string;
  profile_url: string;
  status: string;
  created_at: string;
}

function DashboardContent() {
  const { getToken, userId } = useAuth();
  const router = useRouter();
  const searchParams = useSearchParams();
  const paymentStatus = searchParams.get("payment");
  const urlClerkId = searchParams.get("clerk_id");

  const [inputVal, setInputVal] = useState("");
  const [platform, setPlatform] = useState<"linkedin" | "twitter" | "newsletter" | null>(null);
  const [creators, setCreators] = useState<Creator[]>([]);
  const [loadingList, setLoadingList] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [successMsg, setSuccessMsg] = useState("");
  const [mockUpgraded, setMockUpgraded] = useState(false);

  // Auto-detect platform icon while typing
  useEffect(() => {
    const val = inputVal.trim().toLowerCase();
    if (!val) {
      setPlatform(null);
      return;
    }
    if (val.startsWith("@") || val.includes("twitter.com") || val.includes("x.com")) {
      setPlatform("twitter");
    } else if (val.includes("linkedin.com")) {
      setPlatform("linkedin");
    } else if (val.includes("substack.com") || val.includes("beehiiv.com") || val.includes("medium.com") || val.includes("http")) {
      setPlatform("newsletter");
    } else {
      setPlatform(null);
    }
  }, [inputVal]);

  // Load creators
  const fetchCreators = async () => {
    try {
      const token = await getToken();
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/creators`, {
        headers: {
          "Authorization": `Bearer ${token || "mock-token"}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        setCreators(data);
      }
    } catch (err) {
      console.error("Error loading creators list", err);
    } finally {
      setLoadingList(false);
    }
  };

  useEffect(() => {
    fetchCreators();
  }, []);

  // Handle mock upgrade webhook trigger
  const triggerMockWebhook = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/webhooks/stripe`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          type: "checkout.session.completed",
          data: {
            object: {
              client_reference_id: urlClerkId || userId || "mock_clerk_user_id",
              plan: "premium"
            }
          }
        })
      });
      if (response.ok) {
        setMockUpgraded(true);
        setSuccessMsg("Plan status successfully updated to Premium in PostgreSQL via Webhook simulation!");
      }
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    if (paymentStatus === "mock_success") {
      triggerMockWebhook();
    } else if (paymentStatus === "success") {
      setSuccessMsg("Stripe checkout completed successfully!");
    }
  }, [paymentStatus]);

  // Handle submit creator
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputVal.trim()) return;
    setSubmitting(true);
    setErrorMsg("");
    setSuccessMsg("");

    try {
      const token = await getToken();
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/creators`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token || "mock-token"}`
        },
        body: JSON.stringify({
          profile_url_or_handle: inputVal.trim()
        })
      });

      if (response.ok) {
        const creator = await response.json();
        setInputVal("");
        router.push(`/dashboard/${creator.id}`);
      } else {
        const error = await response.json();
        setErrorMsg(error.detail || "Failed to submit creator profile");
      }
    } catch (err) {
      setErrorMsg("Connection error to backend API");
    } finally {
      setSubmitting(false);
    }
  };

  const getPlatformIcon = (plat: string) => {
    switch (plat) {
      case "linkedin":
        return <LinkedinIcon className="h-5 w-5 text-sky-400" />;
      case "twitter":
        return <XIcon className="h-5 w-5 text-gray-200" />;
      case "newsletter":
        return <Mail className="h-5 w-5 text-indigo-400" />;
      default:
        return <Search className="h-5 w-5 text-gray-400" />;
    }
  };

  return (
    <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 lg:px-8 relative z-10 w-full">
      {/* Stripe payment simulation alert */}
      {successMsg && (
        <div className="mb-8 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4 text-sm text-emerald-300 backdrop-blur-md flex items-center gap-3">
          <CheckCircle className="h-5 w-5 text-emerald-400 shrink-0" />
          <div>
            <span className="font-semibold">Success:</span> {successMsg}
          </div>
        </div>
      )}

      {/* Main heading */}
      <div className="mb-10 text-left">
        <h1 className="text-3xl font-extrabold tracking-tight text-white sm:text-4xl">
          Creator DNA Workspace
        </h1>
        <p className="mt-2 text-gray-400">
          Paste a creator's profile URL to kick off post ingestion and extract their copywriting blueprint.
        </p>
      </div>

      {/* Creator input form card */}
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-md mb-12 shadow-xl">
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div className="flex flex-col gap-2">
            <label htmlFor="url" className="text-sm font-semibold text-gray-200 flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-indigo-400" />
              Creator Handle or Profile Link
            </label>
            <div className="relative rounded-full overflow-hidden flex items-center bg-[#030014] border border-white/10 focus-within:border-indigo-500/50 transition-colors">
              <div className="absolute left-4">
                {getPlatformIcon(platform || "")}
              </div>
              <input
                id="url"
                type="text"
                value={inputVal}
                onChange={(e) => setInputVal(e.target.value)}
                placeholder="e.g. linkedin.com/in/creator, @handle, newsletter.substack.com"
                disabled={submitting}
                className="w-full bg-transparent pl-12 pr-32 py-4 text-sm text-white placeholder-gray-500 outline-none"
              />
              <button
                type="submit"
                disabled={submitting || !inputVal.trim()}
                className="absolute right-2 rounded-full bg-gradient-to-r from-indigo-500 to-purple-500 px-6 py-2 text-xs font-semibold text-white hover:from-indigo-600 hover:to-purple-600 transition-colors flex items-center gap-2 disabled:opacity-50 cursor-pointer"
              >
                {submitting ? (
                  <>
                    <Loader2 className="h-3 w-3 animate-spin" />
                    Analyzing
                  </>
                ) : (
                  <>
                    Analyze DNA
                    <ArrowRight className="h-3.5 w-3.5" />
                  </>
                )}
              </button>
            </div>
          </div>
          {errorMsg && (
            <div className="text-xs text-red-400 flex items-center gap-1.5 mt-1">
              <AlertTriangle className="h-3.5 w-3.5" />
              {errorMsg}
            </div>
          )}
        </form>
      </div>

      {/* Previously Analyzed Creators Section */}
      <div>
        <h3 className="text-xl font-bold text-white mb-6 flex items-center gap-2">
          Your Ingested Profiles
        </h3>
        
        {loadingList ? (
          <div className="flex flex-col items-center justify-center py-12 gap-2 text-gray-400">
            <Loader2 className="h-8 w-8 animate-spin text-indigo-400" />
            <span className="text-sm">Loading profiles...</span>
          </div>
        ) : creators.length === 0 ? (
          <div className="text-center py-16 rounded-2xl border border-dashed border-white/10 bg-white/5 flex flex-col items-center justify-center gap-4">
            <div className="h-12 w-12 rounded-full bg-white/5 border border-white/10 flex items-center justify-center">
              <Plus className="h-6 w-6 text-gray-400" />
            </div>
            <div>
              <p className="font-semibold text-white">No creators submitted yet</p>
              <p className="text-xs text-gray-400 mt-1">Submit your first LinkedIn or Twitter profile above to begin.</p>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {creators.map((c) => (
              <Link 
                key={c.id} 
                href={`/dashboard/${c.id}`}
                className="bg-white/5 border border-white/5 hover:border-indigo-500/30 rounded-2xl p-5 flex flex-col gap-4 group transition-all duration-300 hover:shadow-lg hover:shadow-indigo-500/5 relative overflow-hidden"
              >
                {/* Platform tag */}
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="h-8 w-8 rounded-lg bg-[#030014] border border-white/10 flex items-center justify-center">
                      {getPlatformIcon(c.platform)}
                    </span>
                    <span className="text-xs text-gray-400 capitalize font-medium">{c.platform}</span>
                  </div>
                  {/* Status Badge */}
                  <span className={`text-[10px] px-2 py-0.5 rounded-full border font-semibold capitalize ${
                    c.status === "completed" 
                      ? "bg-emerald-500/10 text-emerald-300 border-emerald-500/20"
                      : c.status === "failed"
                      ? "bg-red-500/10 text-red-300 border-red-500/20"
                      : "bg-indigo-500/10 text-indigo-300 border-indigo-500/20 animate-pulse"
                  }`}>
                    {c.status}
                  </span>
                </div>

                <div>
                  <h4 className="font-bold text-white group-hover:text-indigo-400 transition-colors">
                    {c.platform === "newsletter" ? c.handle : `@${c.handle}`}
                  </h4>
                  <p className="text-xs text-gray-500 truncate mt-1">
                    {c.profile_url}
                  </p>
                </div>

                <div className="flex items-center justify-between mt-2 pt-3 border-t border-white/5 text-[10px] text-gray-400 font-mono">
                  <span>Ingested: {new Date(c.created_at).toLocaleDateString()}</span>
                  <span className="group-hover:translate-x-1 transition-transform flex items-center gap-1 font-semibold text-indigo-400">
                    Open
                    <ArrowRight className="h-3 w-3" />
                  </span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default function Dashboard() {
  return (
    <React.Suspense fallback={
      <div className="flex flex-col items-center justify-center py-24 gap-4 text-gray-400">
        <Loader2 className="h-10 w-10 animate-spin text-indigo-400" />
        <span className="text-sm">Loading Workspace...</span>
      </div>
    }>
      <DashboardContent />
    </React.Suspense>
  );
}
