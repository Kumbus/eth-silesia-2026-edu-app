"use client";

import {
  Award,
  ChevronDown,
  DollarSign,
  Flame,
  Star,
  User,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import CharacterDialog from "@/components/character/CharacterDialog";
import IconWrapper from "@/components/ui/IconWrapper";
import NumberDisplay from "@/components/ui/NumberDisplay";
import { fetchApi } from "@/lib/api";
import { useSmartphoneStore } from "@/store/useSmartphoneStore";
import { useUserStore } from "@/store/useUserStore";
import SmartphoneModal from "../smartphone/SmartphoneModal";
import LeaderboardModal from "./LeaderboardModal";

interface UserBadge {
  id: string;
  badge_key: string;
  name: string;
  content: string;
  xp: number;
  icon_url: string | null;
  earned_at: string;
}

interface UserProfileResponse {
  xp?: number;
  level?: number;
  username?: string;
  full_name?: string;
  avatar_url?: string | null;
  login_streak?: number;
}

interface ScenarioSummary {
  order?: number;
  progress?: {
    task_passed?: boolean;
  };
}

type UserDataUpdate = {
  xp?: number;
  level?: number;
  username?: string;
  avatarUrl?: string | null;
  loginStreak?: number;
};

type GoogleAccountsWindow = Window & {
  google?: {
    accounts?: {
      id?: {
        disableAutoSelect?: () => void;
        cancel?: () => void;
      };
    };
  };
};

function GoogleSafeAvatar({
  src,
  alt,
  className,
}: {
  src: string;
  alt: string;
  className: string;
}) {
  const [failed, setFailed] = useState(false);
  const isSafe = src.startsWith("https://") || src.startsWith("/");

  if (failed || !isSafe) {
    return <User className="rounded-full" size={20} />;
  }

  return (
    <img
      src={src}
      alt={alt}
      referrerPolicy="no-referrer"
      onError={() => setFailed(true)}
      className={className}
    />
  );
}

export default function GlobalGameUI() {
  const router = useRouter();
  const { togglePhone, setDexUnlocked } = useSmartphoneStore();
  const {
    xp,
    balance,
    level,
    username,
    avatarUrl,
    loginStreak,
    isLoggedIn,
    logout,
    setUserData,
  } = useUserStore();

  const [mounted, setMounted] = useState(false);

  const fetchUserDataAndBalance = useCallback(async () => {
    if (!isLoggedIn) return;
    try {
      // 1. Sync the user profile (XP, level, etc.)
      const userRes = (await fetchApi("/api/users/me")) as Response;
      if (userRes.ok) {
        const userData = (await userRes.json()) as UserProfileResponse;
        const updatePayload: UserDataUpdate = {};
        if (userData.xp !== undefined) updatePayload.xp = userData.xp;
        if (userData.level !== undefined) updatePayload.level = userData.level;
        if (userData.username) updatePayload.username = userData.username;
        if (userData.full_name) updatePayload.username = userData.full_name; // Use full name if available
        if (userData.avatar_url !== undefined)
          updatePayload.avatarUrl = userData.avatar_url;
        if (userData.login_streak !== undefined) {
          updatePayload.loginStreak = userData.login_streak;
        }

        if (Object.keys(updatePayload).length > 0) {
          setUserData(updatePayload);
        }
      }

      // 2. Sync total USD value (Net Worth)
      const usdTotalRes = (await fetchApi(
        "/api/users/me/balance/usd-total",
      )) as Response;
      if (usdTotalRes.ok) {
        const usdData = await usdTotalRes.json();
        if (usdData.total_usd !== undefined) {
          const totalAmount = parseFloat(usdData.total_usd);
          if (!Number.isNaN(totalAmount)) {
            setUserData({ balance: totalAmount });
          }
        }
      }

      // 3. Check whether scenario 3 (order=3) is completed -> unlock the exchange
      const scenariosRes = (await fetchApi("/api/scenarios")) as Response;
      if (scenariosRes.ok) {
        const scenarios = (await scenariosRes.json()) as ScenarioSummary[];
        if (Array.isArray(scenarios)) {
          const scenario3 = scenarios.find((s) => s.order === 3);
          if (scenario3?.progress?.task_passed) {
            setDexUnlocked(true);
          }
        }
      }

      // 4. Sync badges
      const badgesRes = (await fetchApi("/api/users/me/badges")) as Response;
      if (badgesRes.ok) {
        const badgeData = await badgesRes.json();
        if (Array.isArray(badgeData)) {
          setBadges(badgeData);
        }
      }
    } catch (e) {
      console.error("Global UI sync error:", e);
    }
  }, [isLoggedIn, setUserData, setDexUnlocked]);

  useEffect(() => {
    setMounted(true);
    fetchUserDataAndBalance();

    // Start polling every 10 seconds
    const interval = setInterval(fetchUserDataAndBalance, 10000);
    return () => clearInterval(interval);
  }, [fetchUserDataAndBalance]);

  const [isLoggingOut, setIsLoggingOut] = useState(false);
  const [isLeaderboardOpen, setIsLeaderboardOpen] = useState(false);
  const [isBadgesOpen, setIsBadgesOpen] = useState(false);
  const [badges, setBadges] = useState<UserBadge[]>([]);

  if (!mounted) return null;

  const handleLogout = () => {
    if (isLoggingOut) return;
    setIsLoggingOut(true);

    // Reset Google auto-select state and cancel any pending prompts (FedCM)
    try {
      const googleWindow = window as GoogleAccountsWindow;
      googleWindow.google?.accounts?.id?.disableAutoSelect?.();
      googleWindow.google?.accounts?.id?.cancel?.();
    } catch (e) {
      console.error("Google session reset error:", e);
    }

    logout();
    router.replace("/login");
  };

  return (
    <>
      <div className="flex-col fixed top-6 right-6 z-[80] flex items-end gap-7">
        <IconWrapper onClick={togglePhone} title="Open virtual smartphone">
          <img
            src="/images/icons/phone.svg"
            alt="Phone"
            className="w-16 h-16"
          />
        </IconWrapper>

        <IconWrapper href="/map" title="Open map">
          <img src="/images/icons/map.svg" alt="Map" className="w-15 h-15" />
        </IconWrapper>

        <IconWrapper
          onClick={() => setIsLeaderboardOpen(true)}
          title="Open leaderboard"
        >
          <img
            src="/images/icons/trophy.svg"
            alt="Leaderboard"
            className="w-16 h-16"
          />
        </IconWrapper>
      </div>
      <div className="fixed bottom-6 right-6 z-[80] flex items-end">
        <IconWrapper onClick={handleLogout} title="Log out">
          <img
            src="/images/icons/door.svg"
            alt="Log out"
            className="w-16 h-16"
          />
        </IconWrapper>
      </div>
      <SmartphoneModal />
      <LeaderboardModal
        isOpen={isLeaderboardOpen}
        onClose={() => setIsLeaderboardOpen(false)}
      />
      <CharacterDialog />
      {isLoggedIn && (
        <div className="fixed top-8 left-4 z-[80] flex items-start gap-4">
          {/* Profile and Badges Container */}
          <div className="flex flex-col items-start gap-2">
            <button
              type="button"
              onClick={() => setIsBadgesOpen(!isBadgesOpen)}
              className="ml-[40px] group cursor-pointer flex items-center gap-3 bg-[#8a5a3a]  backdrop-blur-md p-2 pr-4 rounded-2xl shadow-lg hover:border-blue-400 transition-all active:scale-95"
            >
              <div className="absolute border-[#b86e3d] border-[6px] left-[-20px] w-16 h-16 bg-gradient-to-br from-blue-400 to-blue-600 rounded-full flex items-center justify-center text-white font-bold shadow-inner uppercase">
                {avatarUrl ? (
                  <GoogleSafeAvatar
                    src={avatarUrl}
                    alt="Avatar"
                    className="w-full rounded-full h-full object-cover"
                  />
                ) : (
                  <User className="rounded-full" size={20} />
                )}
                <div className="absolute bg-[#8a5a3a] w-[30px] h-[30px] rounded-full text-center font-black border-5 leading-5 bottom-[-16px] right-[-6px] border-[#b86e3d] ">
                  {level}
                </div>
              </div>
              <div className="flex flex-col pl-[50px]">
                <div className="flex items-center gap-1.5">
                  <span className="text-sm font-bold text-white uppercase tracking-wider">
                    {username}
                  </span>
                  <ChevronDown
                    size={14}
                    className={`text-white transition-transform ${isBadgesOpen ? "rotate-180" : ""}`}
                  />
                </div>
                <div className="flex items-center gap-3">
                  <span className="flex items-center gap-1 text-sm font-bold text-amber-500">
                    <Star size={14} className="fill-amber-500" /> {xp} XP
                  </span>
                  <span className="flex items-center gap-1 text-sm font-bold text-white">
                    <DollarSign size={14} className="text-emerald-500" />{" "}
                    <NumberDisplay value={balance} />
                  </span>
                  {loginStreak > 0 && (
                    <span className="flex items-center gap-1 text-sm font-bold text-orange-400">
                      <Flame
                        size={14}
                        className="fill-orange-400 text-orange-500"
                      />{" "}
                      {loginStreak}
                    </span>
                  )}
                </div>
              </div>
            </button>

            {/* Badges Cabinet */}
            {isBadgesOpen && (
              <div className="w-full max-w-[280px] bg-white/90 backdrop-blur-md rounded-2xl shadow-xl border-2 border-slate-100 p-3 animate-in slide-in-from-top-4 duration-300">
                <div className="flex items-center gap-2 mb-3 px-1 border-b border-slate-100 pb-2">
                  <Award size={16} className="text-amber-500" />
                  <span className="text-[10px] font-black uppercase tracking-widest text-slate-400">
                    Badge Collection
                  </span>
                </div>

                <div className="flex flex-wrap gap-2">
                  {badges.length > 0 ? (
                    badges.map((badge) => (
                      <div
                        key={badge.id}
                        className="group/badge relative w-10 h-10 bg-slate-50 rounded-xl border border-slate-200 flex items-center justify-center hover:bg-amber-50 hover:border-amber-200 transition-colors cursor-help"
                      >
                        {badge.icon_url ? (
                          <img
                            src={badge.icon_url}
                            alt={badge.name}
                            className="w-7 h-7 object-contain"
                          />
                        ) : (
                          <Award
                            size={20}
                            className="text-slate-300 group-hover/badge:text-amber-500 transition-colors"
                          />
                        )}

                        {/* Tooltip */}
                        <div className="absolute left-0 top-full mt-2 w-48 bg-slate-900 text-white p-2 rounded-lg text-[10px] z-50 opacity-0 group-hover/badge:opacity-100 pointer-events-none transition-opacity shadow-xl">
                          <p className="font-black uppercase text-amber-400 mb-1">
                            {badge.name}
                          </p>
                          <p className="font-medium text-slate-300 leading-relaxed">
                            {badge.content}
                          </p>
                          <div className="mt-1 pt-1 border-t border-white/10 flex justify-between text-slate-500">
                            <span>Bonus XP</span>
                            <span className="text-emerald-400">
                              +{badge.xp}
                            </span>
                          </div>
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className="w-full py-4 text-center opacity-30">
                      <Award size={24} className="mx-auto mb-1" />
                      <p className="text-[10px] font-bold">No badges</p>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </>
  );
}
