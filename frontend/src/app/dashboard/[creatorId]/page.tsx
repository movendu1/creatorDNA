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
  FileText
} from "lucide-react";
import { LinkedinIcon, XIcon } from "@/components/icons";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";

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
          // If status is 404/error, go back
          router.push("/dashboard");
        }
      } catch (err) {
        console.error("Error polling creator status", err);
      }
    };

    checkStatus();
    
    // Check status every 3 seconds
    intervalId = setInterval(checkStatus, 3000);

    return () => clearInterval(intervalId);
  }, [creatorId]);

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
        <div className="text-right">
          <span className="text-xs text-gray-500 font-mono">Creator ID: {creatorId}</span>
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
            
            <div className="flex flex-col items-end gap-2 shrink-0">
              <div className="flex items-center gap-2">
                <span className="text-xs text-gray-400 font-mono">Pipeline Status:</span>
                <span className={`text-[10px] px-2.5 py-0.5 rounded-full border font-bold capitalize tracking-wide ${
                  creator?.status === "completed" 
                    ? "bg-emerald-500/10 text-emerald-300 border-emerald-500/20"
                    : creator?.status === "failed"
                    ? "bg-red-500/10 text-red-300 border-red-500/20"
                    : "bg-indigo-500/10 text-indigo-300 border-indigo-500/20 animate-pulse"
                }`}>
                  {creator?.status}
                </span>
              </div>
              <span className="text-[10px] text-gray-500">Registered: {new Date(creator?.created_at || "").toLocaleString()}</span>
            </div>
          </div>

          <AnimatePresence mode="wait">
            {/* Loading/Ingesting State */}
            {(creator?.status === "pending" || creator?.status === "processing") && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="rounded-2xl border border-white/5 bg-white/5 p-12 text-center backdrop-blur-md flex flex-col items-center justify-center gap-4"
              >
                <div className="relative">
                  <div className="absolute inset-0 rounded-full bg-indigo-500/20 blur-xl animate-pulse" />
                  <Loader2 className="h-12 w-12 animate-spin text-indigo-400 relative z-10" />
                </div>
                <h3 className="text-lg font-bold text-white mt-2">Analyzing your creator's content DNA...</h3>
                <p className="text-sm text-gray-400 max-w-md">
                  We are fetching recent posts, mapping format types, and compiling engagement metrics in the background. This typically takes 5 to 15 seconds.
                </p>
                <div className="flex items-center gap-2 bg-[#030014] border border-white/10 rounded-full px-4 py-1.5 text-xs text-gray-400 mt-2 font-mono">
                  <Terminal className="h-3.5 w-3.5 text-indigo-400" />
                  <span>State: Running background task...</span>
                </div>
              </motion.div>
            )}

            {/* Ingestion Failed State */}
            {creator?.status === "failed" && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="rounded-2xl border border-red-500/20 bg-red-500/5 p-8 backdrop-blur-md flex flex-col gap-6"
              >
                <div className="flex items-start gap-4">
                  <div className="h-12 w-12 rounded-xl bg-red-500/10 border border-red-500/20 flex items-center justify-center text-red-400 shrink-0">
                    <AlertTriangle className="h-6 w-6" />
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white">Ingestion Failed</h3>
                    <p className="text-sm text-gray-400 mt-1">
                      The pipeline encountered a missing integration key or credentials exception:
                    </p>
                  </div>
                </div>

                <div className="bg-[#030014] border border-white/10 rounded-xl p-4 font-mono text-xs text-red-300 leading-relaxed overflow-x-auto whitespace-pre-wrap">
                  {job?.error_message || "Unknown error encountered during background ingestion."}
                </div>

                <div className="border-t border-white/5 pt-4 text-xs text-gray-400 flex flex-col gap-2">
                  <p className="font-semibold text-white">How to fix this locally:</p>
                  <ul className="list-disc list-inside flex flex-col gap-1 text-gray-300">
                    <li>Open <code className="bg-[#030014] px-1.5 py-0.5 rounded border border-white/5">backend/.env</code> in your editor.</li>
                    <li>Ensure <code className="bg-[#030014] px-1.5 py-0.5 rounded border border-white/5">ENABLE_MOCK_INGESTION=true</code> is defined.</li>
                    <li>Go back and resubmit the creator link to run the ingestion with mock profile data.</li>
                  </ul>
                </div>
              </motion.div>
            )}

            {/* Ingestion Completed State */}
            {creator?.status === "completed" && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex flex-col gap-10"
              >
                {/* Visual Dashboard Shell Placeholders */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* Overview Card */}
                  <div className="rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-md flex flex-col gap-4 shadow-lg">
                    <div className="flex items-center justify-between">
                      <h3 className="font-bold text-white flex items-center gap-2">
                        <LineChart className="h-4 w-4 text-indigo-400" />
                        Overview
                      </h3>
                      <span className="text-[10px] bg-white/5 border border-white/5 px-2 py-0.5 rounded font-mono text-gray-400">Skeleton</span>
                    </div>
                    {/* Placeholder content */}
                    <div className="flex flex-col gap-3 mt-2">
                      <div className="h-4 bg-white/5 rounded w-3/4 animate-pulse" />
                      <div className="h-4 bg-white/5 rounded w-1/2 animate-pulse" />
                      <div className="h-20 bg-white/5 rounded w-full animate-pulse mt-1" />
                    </div>
                  </div>

                  {/* Content DNA Score Card */}
                  <div className="rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-md flex flex-col gap-4 shadow-lg">
                    <div className="flex items-center justify-between">
                      <h3 className="font-bold text-white flex items-center gap-2">
                        <Fingerprint className="h-4 w-4 text-purple-400" />
                        Content DNA Score
                      </h3>
                      <span className="text-[10px] bg-white/5 border border-white/5 px-2 py-0.5 rounded font-mono text-gray-400">Skeleton</span>
                    </div>
                    {/* Placeholder content */}
                    <div className="flex flex-col gap-3 mt-2">
                      <div className="h-10 bg-white/5 rounded w-1/3 animate-pulse" />
                      <div className="h-4 bg-white/5 rounded w-2/3 animate-pulse" />
                      <div className="h-4 bg-white/5 rounded w-1/2 animate-pulse" />
                      <div className="h-4 bg-white/5 rounded w-3/4 animate-pulse" />
                    </div>
                  </div>

                  {/* Hook Library Card */}
                  <div className="rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-md flex flex-col gap-4 shadow-lg">
                    <div className="flex items-center justify-between">
                      <h3 className="font-bold text-white flex items-center gap-2">
                        <BookOpen className="h-4 w-4 text-pink-400" />
                        Hook Library
                      </h3>
                      <span className="text-[10px] bg-white/5 border border-white/5 px-2 py-0.5 rounded font-mono text-gray-400">Skeleton</span>
                    </div>
                    {/* Placeholder content */}
                    <div className="flex flex-col gap-2 mt-2">
                      <div className="h-8 bg-white/5 rounded w-full animate-pulse" />
                      <div className="h-8 bg-white/5 rounded w-full animate-pulse" />
                      <div className="h-8 bg-white/5 rounded w-5/6 animate-pulse" />
                    </div>
                  </div>

                  {/* Content Framework Library Card */}
                  <div className="rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-md flex flex-col gap-4 shadow-lg">
                    <div className="flex items-center justify-between">
                      <h3 className="font-bold text-white flex items-center gap-2">
                        <FileText className="h-4 w-4 text-sky-400" />
                        Content Framework Library
                      </h3>
                      <span className="text-[10px] bg-white/5 border border-white/5 px-2 py-0.5 rounded font-mono text-gray-400">Skeleton</span>
                    </div>
                    {/* Placeholder content */}
                    <div className="flex flex-col gap-3 mt-2">
                      <div className="h-4 bg-white/5 rounded w-3/4 animate-pulse" />
                      <div className="h-12 bg-white/5 rounded w-full animate-pulse" />
                      <div className="h-4 bg-white/5 rounded w-1/2 animate-pulse" />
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
                      {/* Pagination Controls */}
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
