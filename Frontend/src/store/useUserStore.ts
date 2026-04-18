import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import Cookies from 'js-cookie';

interface UserState {
	// --- DANE UŻYTKOWNIKA ---
	isLoggedIn: boolean;
	username: string | null;

	// --- EKONOMIA I POSTĘP ---
	balance: number; // Stan konta w portfelu (np. startowe 0.15 ETH)
	xp: number; // Punkty doświadczenia
	level: number; // Aktualny poziom (odblokowuje lokacje na mapie)
	avatarUrl: string | null;

	// --- AKCJE (Funkcje modyfikujące stan) ---
	login: (username: string, token: string, refreshToken: string | null, xp: number, level: number) => void;
	logout: () => void;
	addXp: (amount: number) => void;
	modifyBalance: (amount: number) => void; // Może być na plus lub na minus
	levelUp: () => void;
	resetUser: () => void; // Do testów/resetu gry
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

			login: (username, token, refreshToken, xp, level) => {
				Cookies.set('access_token', token, { expires: 7 });
				if (refreshToken) {
					Cookies.set('refresh_token', refreshToken, { expires: 30 });
				}
				set({ isLoggedIn: true, username, xp, level });
			},

			logout: () => {
				Cookies.remove('access_token');
				Cookies.remove('refresh_token');
				set({ isLoggedIn: false, username: null });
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
					balance: 0,
					xp: 0,
					level: 1,
				}),
			setUserData: (data) => set((state) => ({ ...state, ...data })),
		}),
		{
			name: 'eth-silesia-user-storage',
		}
	)
);
