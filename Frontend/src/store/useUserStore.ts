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

	// --- AKCJE (Funkcje modyfikujące stan) ---
	login: (username: string) => void;
	logout: () => void;
	addXp: (amount: number) => void;
	modifyBalance: (amount: number) => void; // Może być na plus lub na minus
	levelUp: () => void;
	resetUser: () => void; // Do testów/resetu gry
}

export const useUserStore = create<UserState>()(
	persist(
		(set) => ({
			isLoggedIn: false,
			username: null,
			balance: 0.15,
			xp: 0,
			level: 1,

			login: (username) => {
				Cookies.set('auth_token', 'zalogowany', { expires: 7 });
				set({ isLoggedIn: true, username });
			},

			logout: () => {
				Cookies.remove('auth_token');
				set({ isLoggedIn: false, username: null });
			},

			addXp: (amount) =>
				set((state) => {
					const newXp = state.xp + amount;
					const newLevel = Math.floor(newXp / 100) + 1;
					return { xp: newXp, level: newLevel };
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
					balance: 0.15,
					xp: 0,
					level: 1,
				}),
		}),
		{
			name: 'eth-silesia-user-storage',
		}
	)
);
