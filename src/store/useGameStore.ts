import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface GameState {
	playerLevel: number;

	completedModules: string[];

	unlockNextLevel: () => void;
	markModuleAsCompleted: (moduleId: string) => void;
	resetProgress: () => void;
}

export const useGameStore = create<GameState>()(
	persist(
		(set) => ({
			playerLevel: 1,
			completedModules: [],

			unlockNextLevel: () =>
				set((state) => ({ playerLevel: state.playerLevel + 1 })),

			markModuleAsCompleted: (moduleId) =>
				set((state) => {
					if (state.completedModules.includes(moduleId)) return state;
					return { completedModules: [...state.completedModules, moduleId] };
				}),

			resetProgress: () => set({ playerLevel: 1, completedModules: [] }),
		}),
		{
			name: 'eth-silesia-game-storage',
		}
	)
);
