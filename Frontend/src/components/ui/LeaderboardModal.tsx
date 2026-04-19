"use client";

import {
  CalendarDays,
  ChevronDown,
  Coins,
  Loader2,
  Star,
  TrendingUp,
  Trophy,
  User,
  X,
} from "lucide-react";
import Image from "next/image";
import { useCallback, useEffect, useRef, useState } from "react";
import { fetchApi } from "@/lib/api";
import Modal from "./Modal";

type LeaderboardItem = {
  rank: number;
  user_id: string;
  full_name: string | null;
  avatar_url: string | null;
  xp?: number;
  level?: number;
  portfolio_value_usdc?: number;
};

interface SeasonSummary {
  id: string;
  starts_at: string;
  ends_at: string;
  is_current: boolean;
  xp_reward_1st: number;
  xp_reward_2nd: number;
  xp_reward_3rd: number;
  badge_id: string | null;
  finalized_at: string | null;
}

interface SeasonRankItem {
  rank: number;
  user_id: string;
  full_name: string | null;
  avatar_url: string | null;
  portfolio_value_usdc: number;
  portfolio_snapshot_usdc: number;
  portfolio_gain_usdc: number;
}

interface SeasonDetailOut extends SeasonSummary {
  ranking: SeasonRankItem[];
}

type LeaderboardTab = "xp" | "trading" | "seasons";

export default function LeaderboardModal({
  isOpen,
  onClose,
}: {
  isOpen: boolean;
  onClose: () => void;
}) {
  const [activeTab, setActiveTab] = useState<LeaderboardTab>("xp");
  const [items, setItems] = useState<LeaderboardItem[]>([]);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const PAGE_SIZE = 15;
  const loadingRef = useRef(false);

  // Season state
  const [seasons, setSeasons] = useState<SeasonSummary[]>([]);
  const [selectedSeasonId, setSelectedSeasonId] = useState<string | null>(null);
  const [seasonRanking, setSeasonRanking] = useState<SeasonRankItem[]>([]);
  const [seasonDetail, setSeasonDetail] = useState<SeasonDetailOut | null>(
    null,
  );
  const [seasonLoading, setSeasonLoading] = useState(false);
  const [seasonDropdownOpen, setSeasonDropdownOpen] = useState(false);

  const observer = useRef<IntersectionObserver | null>(null);
  const lastElementRef = useCallback(
    (node: HTMLDivElement | null) => {
      if (loadingRef.current) return;
      if (observer.current) observer.current.disconnect();
      observer.current = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting && hasMore) {
          setPage((prev) => prev + 1);
        }
      });
      if (node) observer.current.observe(node);
    },
    [hasMore],
  );

  const handleTabChange = (tab: LeaderboardTab) => {
    if (tab === activeTab) return;
    observer.current?.disconnect();
    setSeasonDropdownOpen(false);
    setItems([]);
    setPage(1);
    setHasMore(true);
    setActiveTab(tab);
  };

  // Reset when the modal is opened so stale rows do not flash between sessions.
  useEffect(() => {
    if (!isOpen || activeTab === "seasons") return;
    observer.current?.disconnect();
    setItems([]);
    setPage(1);
    setHasMore(true);
  }, [isOpen, activeTab]);

  // Fetch leaderboard pages. Keep this independent from `loading` so loading
  // state changes do not recreate the effect and reset the list.
  useEffect(() => {
    if (!isOpen || activeTab === "seasons" || loadingRef.current) return;

    let cancelled = false;

    const fetchLeaderboardPage = async () => {
      loadingRef.current = true;
      setLoading(true);
      try {
        const endpoint =
          activeTab === "xp"
            ? "/api/leaderboard/xp"
            : "/api/leaderboard/trading";
        const res = (await fetchApi(endpoint, {
          params: {
            page: page.toString(),
            page_size: PAGE_SIZE.toString(),
          },
        })) as Response;

        if (!cancelled && res.ok) {
          const data = (await res.json()) as LeaderboardItem[];
          setItems((prev) => {
            if (page === 1) return data;

            const seen = new Set(prev.map((item) => item.user_id));
            const next = data.filter((item) => !seen.has(item.user_id));
            return [...prev, ...next];
          });
          setHasMore(data.length === PAGE_SIZE);
        }
      } catch (error) {
        if (!cancelled) {
          console.error("Failed to fetch leaderboard:", error);
        }
      } finally {
        if (!cancelled) {
          loadingRef.current = false;
          setLoading(false);
        }
      }
    };

    fetchLeaderboardPage();

    return () => {
      cancelled = true;
      loadingRef.current = false;
    };
  }, [activeTab, isOpen, page]);

  // Fetch seasons list when seasons tab opens
  useEffect(() => {
    if (!isOpen || activeTab !== "seasons") return;
    const fetchSeasons = async () => {
      try {
        const res = (await fetchApi("/api/seasons/")) as Response;
        if (res.ok) {
          const data: SeasonSummary[] = await res.json();
          setSeasons(data);
          // Select current season by default
          const current = data.find((s) => s.is_current);
          setSelectedSeasonId((previousSeasonId) => {
            if (previousSeasonId) return previousSeasonId;
            return current?.id ?? data[0]?.id ?? null;
          });
        }
      } catch (error) {
        console.error("Failed to fetch seasons:", error);
      }
    };
    fetchSeasons();
  }, [activeTab, isOpen]);

  // Fetch season detail when selected season changes
  useEffect(() => {
    if (!isOpen || activeTab !== "seasons" || !selectedSeasonId) return;
    const fetchSeasonDetail = async () => {
      setSeasonLoading(true);
      try {
        const res = (await fetchApi(
          `/api/seasons/${selectedSeasonId}`,
        )) as Response;
        if (res.ok) {
          const data: SeasonDetailOut = await res.json();
          setSeasonDetail(data);
          setSeasonRanking(data.ranking || []);
        }
      } catch (error) {
        console.error("Failed to fetch season detail:", error);
      } finally {
        setSeasonLoading(false);
      }
    };
    fetchSeasonDetail();
  }, [selectedSeasonId, activeTab, isOpen]);

  const formatSeasonLabel = (season: SeasonSummary) => {
    const start = new Date(season.starts_at).toLocaleDateString();
    const end = new Date(season.ends_at).toLocaleDateString();
    return `${start} – ${end}${season.is_current ? " (Current)" : ""}`;
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
      {/* Backdrop */}
      <button
        type="button"
        aria-label="Close leaderboard"
        className="absolute inset-0 bg-slate-950/60 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Modal Container */}
      <Modal className="relative w-full max-w-2xl 10 rounded-[32px] shadow-2xl overflow-hidden flex flex-col max-h-[85vh]">
        {/* Header */}
        <div className="p-6 border-b border-white/5 flex items-center justify-between ">
          <div className="flex items-center gap-3">
            <div className="w-14 h-14 rounded-xl flex items-center justify-center text-white ">
              <Image
                src="/images/icons/trophy.svg"
                alt="trophy"
                width={120}
                height={120}
              />
            </div>
            <div>
              <h2 className="text-xl font-black text-white uppercase">
                Leaderboard
              </h2>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-2 hover:bg-white/10 rounded-full transition-colors text-slate-400"
          >
            <X strokeWidth={5} color="white" size={24} />
          </button>
        </div>

        {/* Tabs */}
        <div className="p-4 flex gap-2 bg-slate-950/30">
          <button
            type="button"
            onClick={() => handleTabChange("xp")}
            className={`flex-1 py-3 px-4 rounded-xl cursor-pointer font-bold text-lg transition-all flex items-center justify-center gap-2 ${
              activeTab === "xp"
                ? "bg-green-600 text-white "
                : "text-slate-500 hover:bg-white/5"
            }`}
          >
            <Star
              size={20}
              fill={activeTab === "xp" ? "currentColor" : "none"}
            />
            XP
          </button>
          <button
            type="button"
            onClick={() => handleTabChange("trading")}
            className={`flex-1 py-3 px-4 cursor-pointer rounded-xl font-bold text-lg transition-all flex items-center justify-center gap-2 ${
              activeTab === "trading"
                ? "bg-pink-600 text-white shadow-lg shadow-pink-900/40"
                : "text-slate-500 hover:bg-white/5"
            }`}
          >
            <Coins size={24} />
            Trading
          </button>
          <button
            type="button"
            onClick={() => handleTabChange("seasons")}
            className={`flex-1 py-3 px-4 cursor-pointer rounded-xl font-bold text-lg transition-all flex items-center justify-center gap-2 ${
              activeTab === "seasons"
                ? "bg-cyan-600 text-white shadow-lg shadow-cyan-900/40"
                : "text-slate-500 hover:bg-white/5"
            }`}
          >
            <CalendarDays size={20} />
            Seasons
          </button>
        </div>

        {/* Season Selector */}
        {activeTab === "seasons" && seasons.length > 0 && (
          <div className="px-6 pt-4 pb-2 relative">
            <button
              type="button"
              onClick={() => setSeasonDropdownOpen(!seasonDropdownOpen)}
              className="w-full flex items-center justify-between px-4 py-3 rounded-xl bg-slate-800/60 border border-white/10 text-white font-bold cursor-pointer hover:bg-slate-800/80 transition-colors"
            >
              <span className="flex items-center gap-2">
                <CalendarDays size={16} className="text-cyan-400" />
                {seasonDetail
                  ? formatSeasonLabel(seasonDetail)
                  : "Select season..."}
              </span>
              <ChevronDown
                size={18}
                className={`text-slate-400 transition-transform ${seasonDropdownOpen ? "rotate-180" : ""}`}
              />
            </button>
            {seasonDropdownOpen && (
              <div className="absolute left-6 right-6 mt-1 rounded-xl bg-slate-800 border border-white/10 shadow-2xl z-50 max-h-48 overflow-y-auto custom-scrollbar">
                {seasons.map((season) => (
                  <button
                    key={season.id}
                    type="button"
                    onClick={() => {
                      setSelectedSeasonId(season.id);
                      setSeasonDropdownOpen(false);
                    }}
                    className={`w-full text-left px-4 py-3 text-sm font-semibold transition-colors cursor-pointer ${selectedSeasonId === season.id ? "bg-cyan-600/30 text-cyan-300" : "text-slate-300 hover:bg-white/5"}`}
                  >
                    {formatSeasonLabel(season)}
                  </button>
                ))}
              </div>
            )}
          </div>
        )}

        {/* List Container */}
        <div className="flex-1 overflow-y-auto px-6 py-4 space-y-3 custom-scrollbar">
          {activeTab === "seasons" ? (
            <>
              {seasonRanking.map((item, index) => {
                const isTop3 = item.rank <= 3;
                const rankColors = [
                  "bg-amber-500",
                  "bg-slate-400",
                  "bg-orange-600",
                ];
                const gain = Number(item.portfolio_gain_usdc || 0);
                const isPositive = gain >= 0;

                return (
                  <div
                    key={`${item.user_id}-${index}`}
                    className={`group flex items-center justify-between p-4 rounded-2xl bg-[rgba(255,255,255,0.05)] transition-all hover:scale-[1.01]`}
                  >
                    <div className="flex items-center gap-4">
                      <div
                        className={`w-10 h-10 rounded-xl flex items-center justify-center font-black text-lg ${isTop3 ? `bg-gradient-to-br ${rankColors[item.rank - 1]} text-slate-900 shadow-lg shadow-white/5` : "text-slate-500"}`}
                      >
                        {item.rank}
                      </div>
                      <div className="flex items-center gap-3">
                        <div className="w-12 h-12 rounded-full overflow-hidden flex bg-[white] items-center justify-center">
                          {item.avatar_url ? (
                            <img
                              src={item.avatar_url}
                              alt=""
                              referrerPolicy="no-referrer"
                              className="w-full h-full object-cover"
                            />
                          ) : (
                            <User
                              size={24}
                              className="text-slate-600 bg-[white]"
                            />
                          )}
                        </div>
                        <div>
                          <p className="font-bold text-white text-lg">
                            {item.full_name || "Player"}
                          </p>
                          <p className="text-sm text-slate-400">
                            Portfolio: $
                            {Number(
                              item.portfolio_value_usdc || 0,
                            ).toLocaleString(undefined, {
                              maximumFractionDigits: 2,
                            })}
                          </p>
                        </div>
                      </div>
                    </div>

                    <div className="text-right pr-4">
                      <div className="flex flex-col items-end">
                        <span
                          className={`text-lg font-black flex items-center gap-1.5 ${isPositive ? "text-emerald-400" : "text-red-400"}`}
                        >
                          <TrendingUp
                            size={16}
                            className={isPositive ? "" : "rotate-180"}
                          />
                          {isPositive ? "+" : ""}$
                          {gain.toLocaleString(undefined, {
                            maximumFractionDigits: 2,
                          })}
                        </span>
                      </div>
                    </div>
                  </div>
                );
              })}

              {seasonLoading && (
                <div className="py-8 flex items-center justify-center gap-3 text-slate-500">
                  <Loader2 className="animate-spin" size={24} />
                  <span className="font-bold text-sm tracking-wide uppercase">
                    Loading...
                  </span>
                </div>
              )}

              {!seasonLoading && seasonRanking.length === 0 && (
                <div className="flex-1 flex flex-col items-center justify-center py-20 opacity-30">
                  <CalendarDays size={64} className="mb-4" />
                  <p className="font-bold text-lg">No season data</p>
                </div>
              )}
            </>
          ) : (
            <>
              {items.map((item, index) => {
                const isTop3 = item.rank <= 3;
                const rankColors = [
                  "bg-amber-500",
                  "bg-slate-400",
                  "bg-orange-600",
                ];

                return (
                  <div
                    key={`${item.user_id}-${index}`}
                    ref={index === items.length - 1 ? lastElementRef : null}
                    className={`group flex items-center justify-between p-4 rounded-2xl bg-[rgba(255,255,255,0.05)]  transition-all hover:scale-[1.01] ${
                      isTop3 ? "" : ""
                    }`}
                  >
                    <div className="flex items-center gap-4">
                      <div
                        className={`w-10 h-10 rounded-xl flex items-center justify-center font-black text-lg ${
                          isTop3
                            ? `bg-gradient-to-br ${rankColors[item.rank - 1]} text-slate-900 shadow-lg shadow-white/5`
                            : "text-slate-500"
                        }`}
                      >
                        {item.rank}
                      </div>

                      <div className="flex items-center gap-3">
                        <div className="w-12 h-12 rounded-full overflow-hidden flex bg-[white] items-center justify-center">
                          {item.avatar_url ? (
                            <img
                              src={item.avatar_url}
                              alt=""
                              referrerPolicy="no-referrer"
                              className="w-full h-full object-cover"
                            />
                          ) : (
                            <User
                              size={24}
                              className="text-slate-600 bg-[white]"
                            />
                          )}
                        </div>
                        <div>
                          <p className="font-bold text-white text-lg">
                            {item.full_name || "Player"}
                          </p>
                          {activeTab === "xp" && (
                            <p className="text-md font-bold text-slate-200">
                              Level {item.level}
                            </p>
                          )}
                        </div>
                      </div>
                    </div>

                    <div className="text-right pr-4">
                      {activeTab === "xp" ? (
                        <div className="flex flex-col items-end">
                          <span className="text-lg font-black text-amber-500 flex items-center gap-1.5">
                            <Star size={16} fill="currentColor" />{" "}
                            {item.xp?.toLocaleString() || "0"}
                          </span>
                        </div>
                      ) : (
                        <div className="flex flex-col items-end">
                          <span className="text-lg font-black text-emerald-400 flex items-center gap-1.5">
                            $
                            {Number(
                              item.portfolio_value_usdc || 0,
                            ).toLocaleString(undefined, {
                              maximumFractionDigits: 2,
                            })}
                          </span>
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}

              {loading && (
                <div className="py-8 flex items-center justify-center gap-3 text-slate-500">
                  <Loader2 className="animate-spin" size={24} />
                  <span className="font-bold text-sm tracking-wide uppercase">
                    Loading...
                  </span>
                </div>
              )}

              {!loading && items.length === 0 && (
                <div className="flex-1 flex flex-col items-center justify-center py-20 opacity-30">
                  <Trophy size={64} className="mb-4" />
                  <p className="font-bold text-lg">No data</p>
                </div>
              )}
            </>
          )}
        </div>
      </Modal>
    </div>
  );
}
