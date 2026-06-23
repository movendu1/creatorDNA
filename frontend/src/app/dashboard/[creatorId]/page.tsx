"use client";

import React, { useState, useEffect } from "react";
import { useAuth } from "@clerk/nextjs";
import { useParams, useRouter } from "next/navigation";
import { 
  ArrowLeft, 
  Mail, 
  Search, 
  Loader2, 
  AlertTriangle,
  Fingerprint, 
  LineChart, 
  BookOpen, 
  Terminal,
  Clock,
  Heart,
  MessageCircle,
  Share2,
  Eye,
  CheckCircle,
  FileText,
  Copy,
  Check,
  TrendingUp,
  Calendar,
  Sparkles,
  RefreshCw,
  HelpCircle,
  ChevronDown,
  ChevronUp,
  ArrowRight
} from "lucide-react";
import { LinkedinIcon, XIcon } from "@/components/icons";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import { 
  ResponsiveContainer, 
  RadarChart, 
  PolarGrid, 
  PolarAngleAxis, 
  PolarRadiusAxis, 
  Radar 
} from "recharts";

interface Creator {
  id: string;
  user_id: string;
  platform: string;
  handle: string;
  profile_url: string;
  status: string;
  created_at: string;
}

interface IngestionJob {
  id: string;
  creator_id: string;
  status: string;
  started_at: string;
  completed_at: string | null;
  error_message: string | null;
}

interface Post {
  id: string;
  creator_id: string;
  platform_post_id: string | null;
  content_text: string | null;
  format_type: string;
  posted_at: string;
  likes: number;
  comments: number;
  shares: number;
  views: number;
}

interface Hook {
  id: string;
  creator_id: string;
  hook_text: string;
  hook_type: string;
  post_id: string | null;
  frequency_score: number;
  post?: {
    likes: number;
    comments: number;
    shares: number;
    views: number;
    posted_at: string;
    format_type: string;
  } | null;
}

interface Framework {
  id: string;
  creator_id: string;
  name: string;
  steps: string[];
  example_post_id: string | null;
}

export default function CreatorDashboard() {
  const { getToken } = useAuth();
  const params = useParams();
  const router = useRouter();
  const creatorId = params.creatorId as string;

  const [creator, setCreator] = useState<Creator | null>(null);
  const [job, setJob] = useState<IngestionJob | null>(null);
  const [posts, setPosts] = useState<Post[]>([]);
  const [loading, setLoading] = useState(true);
  const [postsPage, setPostsPage] = useState(1);
  const [postsTotalPages, setPostsTotalPages] = useState(1);
  const [postsCount, setPostsCount] = useState(0);
  const [loadingPosts, setLoadingPosts] = useState(false);

  // Analysis variables
  const [analysis, setAnalysis] = useState<any>(null);
  const [dnaScore, setDnaScore] = useState<any[]>([]);
  const [hooks, setHooks] = useState<Hook[]>([]);
  const [frameworks, setFrameworks] = useState<Framework[]>([]);
  const [activeHookTab, setActiveHookTab] = useState<string>("all");
  const [hooksPage, setHooksPage] = useState(1);
  const [hooksTotalPages, setHooksTotalPages] = useState(1);
  const [loadingHooks, setLoadingHooks] = useState(false);
  const [reanalyzing, setReanalyzing] = useState(false);
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [expandedFwId, setExpandedFwId] = useState<string | null>(null);
  const [pollTrigger, setPollTrigger] = useState(0);
  const [isMounted, setIsMounted] = useState(false);

  useEffect(() => {
    setIsMounted(true);
  }, []);

  // Poll creator status
  useEffect(() => {
    let intervalId: NodeJS.Timeout;

    const checkStatus = async () => {
      try {
        const token = await getToken();
        const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/creators/${creatorId}`, {
          headers: {
            "Authorization": `Bearer ${token || "mock-token"}`
          }
        });

        if (response.ok) {
          const data = await response.json();
          setCreator(data.creator);
          setJob(data.job);
          setLoading(false);

          // Stop polling if completed or failed
          if (data.creator.status === "completed" || data.creator.status === "failed") {
            clearInterval(intervalId);
            if (data.creator.status === "completed") {
              fetchPosts(1);
            }
          }
        } else {
          router.push("/dashboard");
        }
      } catch (err) {
        console.error("Error polling creator status", err);
      }
    };

    checkStatus();
    intervalId = setInterval(checkStatus, 3000);

    return () => clearInterval(intervalId);
  }, [creatorId, pollTrigger]);

  // Fetch paginated posts
  const fetchPosts = async (page: number) => {
    setLoadingPosts(true);
    try {
      const token = await getToken();
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/creators/${creatorId}/posts?page=${page}&size=5`,
        {
          headers: {
            "Authorization": `Bearer ${token || "mock-token"}`
          }
        }
      );
      if (response.ok) {
        const data = await response.json();
        setPosts(data.posts);
        setPostsPage(data.page);
        setPostsTotalPages(data.pages);
        setPostsCount(data.total);
      }
    } catch (err) {
      console.error("Error fetching creator posts", err);
    } finally {
      setLoadingPosts(false);
    }
  };

  // Fetch all analysis content
  const fetchAnalysisData = async () => {
    try {
      const token = await getToken();
      const headers = {
        "Authorization": `Bearer ${token || "mock-token"}`
      };

      // 1. Fetch DNA Score
      const dnaResponse = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/creators/${creatorId}/dna-score`,
        { headers }
      );
      if (dnaResponse.ok) {
        const data = await dnaResponse.json();
        setDnaScore(data);
      }

      // 2. Fetch Frameworks
      const fwResponse = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/creators/${creatorId}/frameworks`,
        { headers }
      );
      if (fwResponse.ok) {
        const data = await fwResponse.json();
        setFrameworks(data);
      }

      // 3. Fetch Full Analysis
      const analysisResponse = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/creators/${creatorId}/analysis`,
        { headers }
      );
      if (analysisResponse.ok) {
        const data = await analysisResponse.json();
        setAnalysis(data);
      }

      // 4. Fetch Hooks
      fetchHooks(1, activeHookTab);

    } catch (err) {
      console.error("Error fetching analysis data", err);
    }
  };

  // Fetch hooks with pagination & tab filtering
  const fetchHooks = async (page: number, type: string) => {
    setLoadingHooks(true);
    try {
      const token = await getToken();
      const headers = {
        "Authorization": `Bearer ${token || "mock-token"}`
      };
      const typeParam = type && type !== "all" ? `&hook_type=${type}` : "";
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/creators/${creatorId}/hooks?page=${page}&size=4&sort_by=likes${typeParam}`,
        { headers }
      );
      if (response.ok) {
        const data = await response.json();
        setHooks(data.hooks);
        setHooksPage(data.page);
        setHooksTotalPages(data.pages);
      }
    } catch (err) {
      console.error("Error fetching hooks", err);
    } finally {
      setLoadingHooks(false);
    }
  };

  // Fetch analysis data once status goes completed
  useEffect(() => {
    if (creator?.status === "completed") {
      fetchAnalysisData();
    }
  }, [creator?.status]);

  const handleHookTabChange = (type: string) => {
    setActiveHookTab(type);
    fetchHooks(1, type);
  };

  const handleReanalyze = async () => {
    setReanalyzing(true);
    try {
      const token = await getToken();
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/creators/${creatorId}/analyze`,
        {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${token || "mock-token"}`
          }
        }
      );
      if (response.ok) {
        const data = await response.json();
        setCreator(data);
        // Restart polling
        setPollTrigger(prev => prev + 1);
      }
    } catch (err) {
      console.error("Error triggering analysis", err);
    } finally {
      setReanalyzing(false);
    }
  };

  const copyToClipboard = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const getPlatformIcon = (plat?: string) => {
    switch (plat) {
      case "linkedin":
        return <LinkedinIcon className="h-5 w-5 text-sky-400" />;
      case "twitter":
        return <XIcon className="h-5 w-5 text-white" />;
      case "newsletter":
        return <Mail className="h-5 w-5 text-indigo-400" />;
      default:
        return <Search className="h-5 w-5 text-gray-400" />;
    }
  };

  const getFormatBadge = (fmt: string) => {
    const style = "text-[10px] uppercase font-mono px-2 py-0.5 rounded border ";
    switch (fmt) {
      case "text":
        return <span className={style + "bg-yellow-500/10 text-yellow-300 border-yellow-500/20"}>Text</span>;
      case "image":
        return <span className={style + "bg-blue-500/10 text-blue-300 border-blue-500/20"}>Image</span>;
      case "video":
        return <span className={style + "bg-red-500/10 text-red-300 border-red-500/20"}>Video</span>;
      case "carousel":
        return <span className={style + "bg-purple-500/10 text-purple-300 border-purple-500/20"}>Carousel</span>;
      case "article":
      case "newsletter":
        return <span className={style + "bg-indigo-500/10 text-indigo-300 border-indigo-500/20"}>Article</span>;
      default:
        return <span className={style + "bg-gray-500/10 text-gray-300 border-gray-500/20"}>{fmt}</span>;
    }
  };

  const getActiveStepIndex = (status?: string) => {
    switch (status) {
      case "pending":
        return 0;
      case "processing":
        return 1;
      case "analyzing_embeddings":
        return 2;
      case "analyzing_hooks":
        return 3;
      case "analyzing_writing_style":
        return 4;
      case "analyzing_storytelling":
        return 5;
      case "analyzing_psychology":
      case "analyzing_audience":
        return 6;
      case "completed":
        return 7;
      default:
        return 0;
    }
  };

  const pipelineSteps = [
    { label: "Queueing Job", desc: "Setting up AI worker thread" },
    { label: "Post Ingestion", desc: "Downloading recent post history & metadata" },
    { label: "Vector Embeddings", desc: "Structuring post segments in ChromaDB" },
    { label: "Hook Analysis", desc: "Extracting hook types & curiosity loops" },
    { label: "Style Profiling", desc: "Mapping formatting, length & reading level" },
    { label: "Storytelling Breakdown", desc: "Abstracting narrative blueprints & frameworks" },
    { label: "Psychology & Engagement", desc: "Aggregating triggers & optimization tips" }
  ];

  const getPostContentById = (id: string | null) => {
    if (!id) return null;
    const p = posts.find(item => item.id === id);
    return p ? p.content_text : null;
  };

  const activeStep = getActiveStepIndex(creator?.status);
  const isAnalyzing = !!(creator && creator.status !== "completed" && creator.status !== "failed");

  return (
    <div className="mx-auto max-w-5xl px-4 py-8 sm:px-6 lg:px-8 relative z-10 w-full flex flex-col gap-6">
      {/* Navigation and Title */}
      <div className="flex items-center justify-between border-b border-white/5 pb-4">
        <Link 
          href="/dashboard"
          className="inline-flex items-center gap-2 text-xs font-semibold text-gray-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Workspace
        </Link>
        <div className="text-right flex items-center gap-4">
          {creator?.status === "completed" && (
            <button
              onClick={handleReanalyze}
              disabled={reanalyzing || isAnalyzing}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-white/10 bg-white/5 text-xs text-gray-300 hover:bg-white/10 disabled:opacity-50 transition-all cursor-pointer font-semibold"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${reanalyzing ? 'animate-spin' : ''}`} />
              Re-analyze DNA
            </button>
          )}
          <span className="text-xs text-gray-500 font-mono hidden sm:inline">Creator ID: {creatorId}</span>
        </div>
      </div>

      {loading ? (
        <div className="flex flex-col items-center justify-center py-24 gap-4 text-gray-400">
          <Loader2 className="h-10 w-10 animate-spin text-indigo-400" />
          <span className="text-sm">Retrieving profile status...</span>
        </div>
      ) : (
        <div className="flex flex-col gap-8">
          {/* Creator Profile Header */}
          <div className="rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-md flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-xl">
            <div className="flex items-center gap-4">
              <div className="h-16 w-16 rounded-full bg-gradient-to-tr from-indigo-500/20 to-purple-500/20 border border-white/10 flex items-center justify-center text-2xl font-bold text-indigo-300">
                {creator?.handle.slice(0, 2).toUpperCase()}
              </div>
              <div className="flex flex-col">
                <div className="flex items-center gap-2">
                  <h2 className="text-2xl font-bold text-white">
                    {creator?.platform === "newsletter" ? creator?.handle : `@${creator?.handle}`}
                  </h2>
                  <span className="h-8 w-8 rounded-lg bg-[#030014] border border-white/10 flex items-center justify-center shrink-0">
                    {getPlatformIcon(creator?.platform)}
                  </span>
                </div>
                <a 
                  href={creator?.profile_url} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="text-xs text-gray-400 hover:underline hover:text-indigo-400 mt-1 truncate max-w-sm sm:max-w-md"
                >
                  {creator?.profile_url}
                </a>
              </div>
            </div>
            
            <div className="flex flex-col items-start sm:items-end gap-2 shrink-0">
              <div className="flex items-center gap-2">
                <span className="text-xs text-gray-400 font-mono">Pipeline Status:</span>
                <span className={`text-[10px] px-2.5 py-0.5 rounded-full border font-bold capitalize tracking-wide ${
                  creator?.status === "completed" 
                    ? "bg-emerald-500/10 text-emerald-300 border-emerald-500/20"
                    : creator?.status === "failed"
                    ? "bg-red-500/10 text-red-300 border-red-500/20"
                    : "bg-indigo-500/10 text-indigo-300 border-indigo-500/20 animate-pulse"
                }`}>
                  {creator?.status.replace("_", " ")}
                </span>
              </div>
              <span className="text-[10px] text-gray-500">Registered: {new Date(creator?.created_at || "").toLocaleString()}</span>
            </div>
          </div>

          <AnimatePresence mode="wait">
            {/* Real-time Progress Stepper */}
            {isAnalyzing && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="rounded-2xl border border-white/10 bg-white/5 p-8 backdrop-blur-md flex flex-col gap-6 shadow-xl"
              >
                <div className="flex items-center justify-between border-b border-white/5 pb-4">
                  <div className="flex items-center gap-3">
                    <Loader2 className="h-5 w-5 animate-spin text-indigo-400" />
                    <h3 className="font-bold text-white text-lg">AI Content DNA Pipeline</h3>
                  </div>
                  <span className="text-xs text-indigo-300 font-mono bg-indigo-500/10 px-2.5 py-1 rounded border border-indigo-500/20 animate-pulse">
                    Stage {activeStep + 1} of 8
                  </span>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mt-2">
                  <div className="flex flex-col gap-3">
                    <p className="text-sm text-gray-400 leading-relaxed">
                      Our multi-agent graph orchestrates 6 separate LLM analysis nodes in parallel to reverse-engineer storytelling frameworks, style formulas, emotional hooks, and engagement drivers.
                    </p>
                    <div className="flex items-center gap-2 bg-[#030014]/60 border border-white/5 rounded-xl px-4 py-3 text-xs text-gray-400 mt-2 font-mono">
                      <Terminal className="h-4 w-4 text-indigo-400 shrink-0" />
                      <div>
                        <div className="text-indigo-300 font-bold">Process Event Logs:</div>
                        <div className="text-[10px] text-gray-500 mt-1">
                          [SYSTEM] Invoking: app.services.agents.{pipelineSteps[Math.min(activeStep, 6)].label.toLowerCase().replace(" ", "_")}
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Stepper Visualizer */}
                  <div className="flex flex-col gap-4 relative border-l border-white/10 pl-6 ml-2 md:ml-4">
                    {pipelineSteps.map((step, idx) => {
                      const isCompleted = idx < activeStep;
                      const isActive = idx === activeStep;
                      return (
                        <div key={idx} className="relative flex items-start gap-3">
                          {/* Indicator Dot */}
                          <div className={`absolute -left-[31px] top-1.5 h-3.5 w-3.5 rounded-full border flex items-center justify-center transition-all duration-500 ${
                            isCompleted 
                              ? "bg-emerald-500 border-emerald-400 text-white scale-110 shadow-[0_0_8px_rgba(16,185,129,0.5)]" 
                              : isActive 
                              ? "bg-indigo-500 border-indigo-400 scale-125 shadow-[0_0_12px_rgba(99,102,241,0.8)] animate-pulse" 
                              : "bg-[#0c0a24] border-white/20"
                          }`}>
                            {isCompleted && <span className="text-[8px] font-bold">✓</span>}
                          </div>

                          <div className="flex flex-col">
                            <span className={`text-xs font-bold transition-colors ${
                              isCompleted 
                                ? "text-emerald-400" 
                                : isActive 
                                ? "text-indigo-300" 
                                : "text-gray-500"
                            }`}>
                              {step.label}
                            </span>
                            <span className="text-[10px] text-gray-400 mt-0.5">{step.desc}</span>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </motion.div>
            )}

            {/* Ingestion Failed State */}
            {creator?.status === "failed" && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="rounded-2xl border border-red-500/20 bg-red-500/5 p-8 backdrop-blur-md flex flex-col gap-6 shadow-xl"
              >
                <div className="flex items-start gap-4">
                  <div className="h-12 w-12 rounded-xl bg-red-500/10 border border-red-500/20 flex items-center justify-center text-red-400 shrink-0">
                    <AlertTriangle className="h-6 w-6" />
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white">Analysis Pipeline Failed</h3>
                    <p className="text-sm text-gray-400 mt-1">
                      The execution chain failed to complete due to an exception inside the LangGraph workflow:
                    </p>
                  </div>
                </div>

                <div className="bg-[#030014] border border-white/10 rounded-xl p-4 font-mono text-xs text-red-300 leading-relaxed overflow-x-auto whitespace-pre-wrap">
                  {job?.error_message || "Pipeline execution failed. No additional error details were returned by the server."}
                </div>

                <div className="border-t border-white/5 pt-4 text-xs text-gray-400 flex flex-col gap-2">
                  <p className="font-semibold text-white">Troubleshooting Steps:</p>
                  <ul className="list-disc list-inside flex flex-col gap-1 text-gray-300">
                    <li>If you do not have an active OpenAI API key, check that <code className="bg-[#030014] px-1.5 py-0.5 rounded border border-white/5 font-mono">ENABLE_MOCK_INGESTION=true</code> is set in your backend `.env` file to trigger the hybrid fallback pipelines.</li>
                    <li>Click <button onClick={handleReanalyze} className="text-indigo-400 underline cursor-pointer">Re-analyze DNA</button> to restart the queue.</li>
                  </ul>
                </div>
              </motion.div>
            )}

            {/* Ingestion Completed State */}
            {creator?.status === "completed" && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex flex-col gap-8"
              >
                {/* Visual Dashboard Shell */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                  {/* Overview Card */}
                  <div className="lg:col-span-2 rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-md flex flex-col gap-4 shadow-lg justify-between">
                    <div className="flex items-center justify-between border-b border-white/5 pb-3">
                      <h3 className="font-bold text-white flex items-center gap-2 text-base">
                        <LineChart className="h-4 w-4 text-indigo-400" />
                        Engagement & Metrics Overview
                      </h3>
                      <span className="text-[10px] bg-indigo-500/10 border border-indigo-500/20 px-2 py-0.5 rounded font-mono text-indigo-300">Real Data</span>
                    </div>

                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-2">
                      <div className="flex flex-col gap-1 bg-[#0c0a24]/50 border border-white/5 rounded-xl p-3.5">
                        <span className="text-[10px] text-gray-400 font-semibold uppercase tracking-wider font-mono">Total Posts</span>
                        <span className="text-2xl font-black text-white">{postsCount}</span>
                      </div>
                      <div className="flex flex-col gap-1 bg-[#0c0a24]/50 border border-white/5 rounded-xl p-3.5">
                        <span className="text-[10px] text-gray-400 font-semibold uppercase tracking-wider font-mono">Avg Likes</span>
                        <span className="text-2xl font-black text-indigo-300">
                          {analysis?.engagement?.avg_likes || Math.round(posts.reduce((acc, p) => acc + p.likes, 0) / (posts.length || 1))}
                        </span>
                      </div>
                      <div className="flex flex-col gap-1 bg-[#0c0a24]/50 border border-white/5 rounded-xl p-3.5">
                        <span className="text-[10px] text-gray-400 font-semibold uppercase tracking-wider font-mono">Avg Comments</span>
                        <span className="text-2xl font-black text-purple-300">
                          {analysis?.engagement?.avg_comments || Math.round(posts.reduce((acc, p) => acc + p.comments, 0) / (posts.length || 1))}
                        </span>
                      </div>
                      <div className="flex flex-col gap-1 bg-[#0c0a24]/50 border border-white/5 rounded-xl p-3.5">
                        <span className="text-[10px] text-gray-400 font-semibold uppercase tracking-wider font-mono">Eng. Rate</span>
                        <span className="text-2xl font-black text-pink-300">
                          {analysis?.engagement?.average_engagement_rate ? `${analysis.engagement.average_engagement_rate}` : "N/A"}
                        </span>
                      </div>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-1">
                      {/* Formats & Times */}
                      <div className="flex flex-col gap-2">
                        <span className="text-xs text-gray-400 font-mono flex items-center gap-1">
                          <TrendingUp className="h-3.5 w-3.5 text-indigo-400" /> Best Performing Formats
                        </span>
                        <div className="flex flex-wrap gap-1.5">
                          {analysis?.engagement?.best_formats?.map((fmt: string, idx: number) => (
                            <span key={idx} className="text-xs bg-indigo-500/10 text-indigo-300 px-2.5 py-1 rounded-md border border-indigo-500/20 font-bold capitalize">
                              {fmt}
                            </span>
                          )) || <span className="text-xs text-gray-500 font-mono">No data</span>}
                        </div>
                      </div>

                      <div className="flex flex-col gap-2">
                        <span className="text-xs text-gray-400 font-mono flex items-center gap-1">
                          <Calendar className="h-3.5 w-3.5 text-purple-400" /> Optimal Publishing Slots
                        </span>
                        <div className="flex flex-wrap gap-1.5">
                          {analysis?.engagement?.best_posting_times?.map((time: string, idx: number) => (
                            <span key={idx} className="text-xs bg-purple-500/10 text-purple-300 px-2.5 py-1 rounded-md border border-purple-500/20 font-bold">
                              {time}
                            </span>
                          )) || <span className="text-xs text-gray-500 font-mono">No data</span>}
                        </div>
                      </div>
                    </div>

                    {/* Recommendations */}
                    <div className="border-t border-white/5 pt-3 mt-1">
                      <span className="text-xs text-gray-400 font-mono flex items-center gap-1 mb-2">
                        <Sparkles className="h-3.5 w-3.5 text-yellow-400" /> Optimization Recommendations
                      </span>
                      <ul className="flex flex-col gap-1.5">
                        {analysis?.engagement?.ranked_recommendations?.map((rec: string, idx: number) => (
                          <li key={idx} className="text-xs text-gray-300 flex items-start gap-2">
                            <span className="text-indigo-400 font-mono mt-0.5">▸</span>
                            <span>{rec}</span>
                          </li>
                        )) || (
                          <li className="text-xs text-gray-500 font-mono">Calculating recommendation insights...</li>
                        )}
                      </ul>
                    </div>
                  </div>

                  {/* Content DNA Score Card */}
                  <div className="rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-md flex flex-col gap-4 shadow-lg justify-between">
                    <div className="flex items-center justify-between border-b border-white/5 pb-3">
                      <h3 className="font-bold text-white flex items-center gap-2 text-base">
                        <Fingerprint className="h-4 w-4 text-purple-400" />
                        Content DNA Score
                      </h3>
                      <span className="text-[10px] bg-purple-500/10 border border-purple-500/20 px-2 py-0.5 rounded font-mono text-purple-300">Radar</span>
                    </div>

                    {isMounted && dnaScore.length > 0 ? (
                      <div className="h-[260px] w-full flex items-center justify-center">
                        <ResponsiveContainer width="100%" height="100%">
                          <RadarChart cx="50%" cy="50%" outerRadius="80%" data={dnaScore}>
                            <PolarGrid stroke="#ffffff" strokeOpacity={0.08} />
                            <PolarAngleAxis 
                              dataKey="subject" 
                              tick={{ fill: "#a1a1aa", fontSize: 10, fontFamily: "monospace" }} 
                            />
                            <PolarRadiusAxis 
                              angle={30} 
                              domain={[0, 100]} 
                              tick={{ fill: "#6b7280", fontSize: 8 }}
                              stroke="#ffffff"
                              strokeOpacity={0.05}
                            />
                            <Radar
                              name="DNA Score"
                              dataKey="score"
                              stroke="#818cf8"
                              fill="#818cf8"
                              fillOpacity={0.2}
                            />
                          </RadarChart>
                        </ResponsiveContainer>
                      </div>
                    ) : (
                      <div className="h-[260px] flex items-center justify-center text-gray-500 text-xs font-mono">
                        Awaiting score mappings...
                      </div>
                    )}

                    <div className="text-[10px] text-gray-500 text-center font-mono leading-normal border-t border-white/5 pt-2">
                      Computed from psychology triggers, formatting syntax, and structural patterns.
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  {/* Hook Library Card */}
                  <div className="rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-md flex flex-col gap-4 shadow-lg">
                    <div className="flex items-center justify-between border-b border-white/5 pb-3">
                      <h3 className="font-bold text-white flex items-center gap-2 text-base">
                        <BookOpen className="h-4 w-4 text-pink-400" />
                        Hook Library
                      </h3>
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => fetchHooks(hooksPage - 1, activeHookTab)}
                          disabled={hooksPage === 1 || loadingHooks}
                          className="px-2 py-1 rounded bg-white/5 border border-white/10 text-[10px] text-gray-400 hover:text-white disabled:opacity-30 cursor-pointer"
                        >
                          Prev
                        </button>
                        <span className="text-[10px] text-gray-400 font-mono">Page {hooksPage}/{hooksTotalPages}</span>
                        <button
                          onClick={() => fetchHooks(hooksPage + 1, activeHookTab)}
                          disabled={hooksPage === hooksTotalPages || loadingHooks}
                          className="px-2 py-1 rounded bg-white/5 border border-white/10 text-[10px] text-gray-400 hover:text-white disabled:opacity-30 cursor-pointer"
                        >
                          Next
                        </button>
                      </div>
                    </div>

                    {/* Filter Tabs */}
                    <div className="flex items-center gap-1.5 overflow-x-auto pb-2 scrollbar-thin scrollbar-track-transparent">
                      {["all", "contrarian", "story", "data", "authority", "curiosity-loop", "prediction"].map((tab) => (
                        <button
                          key={tab}
                          onClick={() => handleHookTabChange(tab)}
                          className={`text-[10px] px-2.5 py-1 rounded-md border font-semibold capitalize shrink-0 cursor-pointer transition-all ${
                            activeHookTab === tab 
                              ? "bg-pink-500/10 text-pink-300 border-pink-500/30"
                              : "bg-[#030014]/50 text-gray-400 border-white/5 hover:text-white hover:bg-white/5"
                          }`}
                        >
                          {tab.replace("-", " ")}
                        </button>
                      ))}
                    </div>

                    {loadingHooks ? (
                      <div className="flex items-center justify-center py-12 text-gray-400">
                        <Loader2 className="h-5 w-5 animate-spin text-pink-400 mr-2" />
                        <span className="text-xs">Filtering hooks...</span>
                      </div>
                    ) : hooks.length === 0 ? (
                      <div className="flex flex-col items-center justify-center py-12 text-gray-500 text-xs font-mono">
                        No hooks found matching this category.
                      </div>
                    ) : (
                      <div className="flex flex-col gap-3">
                        {hooks.map((h) => (
                          <div 
                            key={h.id} 
                            className="bg-[#0c0a24]/30 border border-white/5 rounded-xl p-4 flex flex-col gap-2 relative group hover:border-pink-500/20 transition-all"
                          >
                            <div className="flex items-center justify-between">
                              <span className="text-[9px] uppercase font-mono tracking-wider font-bold bg-pink-500/10 text-pink-300 border border-pink-500/20 px-2 py-0.5 rounded-md">
                                {h.hook_type}
                              </span>
                              <div className="flex items-center gap-3">
                                {h.post && (
                                  <span className="text-[10px] text-gray-400 font-mono flex items-center gap-1">
                                    <Heart className="h-3 w-3 text-rose-500" /> {h.post.likes}
                                  </span>
                                )}
                                <button
                                  onClick={() => copyToClipboard(h.hook_text, h.id)}
                                  className="text-gray-400 hover:text-white p-1 hover:bg-white/5 rounded transition-all cursor-pointer"
                                  title="Copy hook to clipboard"
                                >
                                  {copiedId === h.id ? (
                                    <Check className="h-3 w-3 text-emerald-400" />
                                  ) : (
                                    <Copy className="h-3 w-3" />
                                  )}
                                </button>
                              </div>
                            </div>
                            <blockquote className="text-xs text-gray-300 italic leading-relaxed border-l-2 border-pink-500/30 pl-2">
                              "{h.hook_text}"
                            </blockquote>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Content Framework Library Card */}
                  <div className="rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-md flex flex-col gap-4 shadow-lg justify-between">
                    <div className="flex flex-col gap-1 border-b border-white/5 pb-3">
                      <h3 className="font-bold text-white flex items-center gap-2 text-base">
                        <FileText className="h-4 w-4 text-sky-400" />
                        Content Framework Library
                      </h3>
                    </div>

                    <div className="flex flex-col gap-4 flex-1 mt-2">
                      {frameworks.length === 0 ? (
                        <div className="flex flex-col items-center justify-center py-16 text-gray-500 text-xs font-mono">
                          Awaiting structural frameworks...
                        </div>
                      ) : (
                        frameworks.map((fw) => {
                          const isExpanded = expandedFwId === fw.id;
                          const postText = getPostContentById(fw.example_post_id);
                          return (
                            <div 
                              key={fw.id} 
                              className="bg-[#0c0a24]/30 border border-white/5 rounded-xl p-4 flex flex-col gap-3 hover:border-sky-500/20 transition-all"
                            >
                              <div className="flex items-center justify-between">
                                <h4 className="text-xs font-bold text-sky-300 font-mono">{fw.name}</h4>
                                <span className="text-[9px] font-mono text-gray-500">
                                  {fw.steps.length} Steps
                                </span>
                              </div>

                              {/* Horizontal Steps Visualizer */}
                              <div className="flex flex-wrap items-center gap-1.5 bg-[#030014]/40 p-2.5 rounded-lg border border-white/5">
                                {fw.steps.map((step, idx) => (
                                  <React.Fragment key={idx}>
                                    <span className="text-[10px] bg-sky-500/10 text-sky-300 border border-sky-500/20 px-2 py-0.5 rounded font-mono font-medium">
                                      {step}
                                    </span>
                                    {idx < fw.steps.length - 1 && (
                                      <ArrowRight className="h-2.5 w-2.5 text-gray-500 shrink-0" />
                                    )}
                                  </React.Fragment>
                                ))}
                              </div>

                              {/* Accordion Example Post */}
                              {fw.example_post_id && postText && (
                                <div className="border-t border-white/5 pt-2">
                                  <button
                                    onClick={() => setExpandedFwId(isExpanded ? null : fw.id)}
                                    className="flex items-center gap-1 text-[10px] text-gray-400 hover:text-white cursor-pointer font-semibold"
                                  >
                                    {isExpanded ? (
                                      <>
                                        <ChevronUp className="h-3.5 w-3.5 text-sky-400" />
                                        Hide Example Post Reference
                                      </>
                                    ) : (
                                      <>
                                        <ChevronDown className="h-3.5 w-3.5 text-sky-400" />
                                        View Example Post Reference
                                      </>
                                    )}
                                  </button>

                                  <AnimatePresence>
                                    {isExpanded && (
                                      <motion.div
                                        initial={{ height: 0, opacity: 0 }}
                                        animate={{ height: "auto", opacity: 1 }}
                                        exit={{ height: 0, opacity: 0 }}
                                        className="overflow-hidden mt-2"
                                      >
                                        <p className="bg-[#030014]/60 p-3 rounded-lg border border-white/5 text-[11px] text-gray-400 leading-relaxed whitespace-pre-wrap italic">
                                          {postText}
                                        </p>
                                      </motion.div>
                                    )}
                                  </AnimatePresence>
                                </div>
                              )}
                            </div>
                          );
                        })
                      )}
                    </div>
                  </div>
                </div>

                {/* Ingested Posts Section */}
                <div className="border-t border-white/5 pt-8">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
                    <div>
                      <h3 className="text-xl font-bold text-white">Ingested Posts Timeline</h3>
                      <p className="text-xs text-gray-400 mt-1">Showing {posts.length} of {postsCount} total posts extracted.</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <button
                        onClick={() => fetchPosts(postsPage - 1)}
                        disabled={postsPage === 1 || loadingPosts}
                        className="px-3 py-1.5 rounded-lg border border-white/10 bg-white/5 text-xs text-gray-300 hover:bg-white/10 disabled:opacity-50 transition-colors cursor-pointer"
                      >
                        Previous
                      </button>
                      <span className="text-xs text-gray-400 font-mono">Page {postsPage} of {postsTotalPages}</span>
                      <button
                        onClick={() => fetchPosts(postsPage + 1)}
                        disabled={postsPage === postsTotalPages || loadingPosts}
                        className="px-3 py-1.5 rounded-lg border border-white/10 bg-white/5 text-xs text-gray-300 hover:bg-white/10 disabled:opacity-50 transition-colors cursor-pointer"
                      >
                        Next
                      </button>
                    </div>
                  </div>

                  {loadingPosts ? (
                    <div className="flex items-center justify-center py-12 text-gray-400">
                      <Loader2 className="h-6 w-6 animate-spin text-indigo-400 mr-2" />
                      <span className="text-xs">Loading page...</span>
                    </div>
                  ) : (
                    <div className="flex flex-col gap-4">
                      {posts.map((post) => (
                        <div 
                          key={post.id} 
                          className="bg-white/5 border border-white/5 rounded-xl p-5 flex flex-col gap-4 hover:border-white/10 transition-colors"
                        >
                          <div className="flex items-center justify-between gap-2 border-b border-white/5 pb-2.5">
                            <div className="flex items-center gap-2">
                              {getFormatBadge(post.format_type)}
                              <span className="text-[10px] text-gray-500 font-mono">ID: {post.platform_post_id}</span>
                            </div>
                            <span className="text-[10px] text-gray-400 font-mono flex items-center gap-1">
                              <Clock className="h-3 w-3 text-indigo-400" />
                              {new Date(post.posted_at).toLocaleString()}
                            </span>
                          </div>

                          <p className="text-sm text-gray-300 whitespace-pre-wrap leading-relaxed">
                            {post.content_text}
                          </p>

                          <div className="flex items-center gap-6 text-xs text-gray-400 font-mono mt-2 pt-2 border-t border-white/5">
                            <span className="flex items-center gap-1.5">
                              <Heart className="h-3.5 w-3.5 text-rose-500" />
                              {post.likes}
                            </span>
                            <span className="flex items-center gap-1.5">
                              <MessageCircle className="h-3.5 w-3.5 text-sky-400" />
                              {post.comments}
                            </span>
                            <span className="flex items-center gap-1.5">
                              <Share2 className="h-3.5 w-3.5 text-emerald-400" />
                              {post.shares}
                            </span>
                            {post.views > 0 && (
                              <span className="flex items-center gap-1.5">
                                <Eye className="h-3.5 w-3.5 text-purple-400" />
                                {post.views}
                              </span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      )}
    </div>
  );
}
