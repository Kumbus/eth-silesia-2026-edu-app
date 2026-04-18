import Cookies from "js-cookie";
import { create } from "zustand";
import { persist } from "zustand/middleware";

interface UserState {
  // --- USER DATA ---
  isLoggedIn: boolean;
  username: string | null;

  // --- ECONOMY AND PROGRESS ---
  balance: number; // Wallet account balance (e.g. starting 0.15 ETH)
  xp: number; // Experience points
  level: number; // Current level (unlocks map locations)
  avatarUrl: string | null;
  loginStreak: number;

  // --- ACTIONS (State-modifying functions) ---
  login: (
    username: string,
    token: string,
    refreshToken: string | null,
    xp: number,
    level: number,
    avatarUrl?: string | null,
  ) => void;
  logout: () => void;
  addXp: (amount: number) => void;
  modifyBalance: (amount: number) => void; // Can be positive or negative
  levelUp: () => void;
  resetUser: () => void; // For tests/game reset
  setUserData: (data: Partial<UserState>) => void;
}

export const useUserStore = create<UserState>()(
  persist(
    (set) => ({
      isLoggedIn: false,
      username: null,
      balance: 0,
      xp: 0,
      level: 1,
      avatarUrl: null,
      loginStreak: 0,

      login: (username, token, refreshToken, xp, level, avatarUrl = null) => {
        Cookies.set("access_token", token, { expires: 7 });
        if (refreshToken) {
          Cookies.set("refresh_token", refreshToken, { expires: 30 });
        }
        set({ isLoggedIn: true, username, xp, level, avatarUrl });
      },

      logout: () => {
        Cookies.remove("access_token");
        Cookies.remove("refresh_token");
        set({
          isLoggedIn: false,
          username: null,
          avatarUrl: null,
          loginStreak: 0,
        });
      },

      addXp: (amount) =>
        set((state) => {
          const newXp = state.xp + amount;
          return { xp: newXp };
        }),

      modifyBalance: (amount) =>
        set((state) => ({
          balance: parseFloat((state.balance + amount).toFixed(4)),
        })),

      levelUp: () => set((state) => ({ level: state.level + 1 })),

      resetUser: () =>
        set({
          isLoggedIn: false,
          username: null,
          avatarUrl: null,
          balance: 0,
          xp: 0,
          level: 1,
          loginStreak: 0,
        }),
      setUserData: (data) => set((state) => ({ ...state, ...data })),
    }),
    {
      name: "eth-silesia-user-storage",
      partialize: (state) => ({
        isLoggedIn: state.isLoggedIn,
        username: state.username,
        balance: state.balance,
        xp: state.xp,
        level: state.level,
        avatarUrl: state.avatarUrl,
        loginStreak: state.loginStreak,
      }),
    },
  ),
);
