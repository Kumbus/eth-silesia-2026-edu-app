import { create } from 'zustand';

interface SmartphoneState {
	isOpen: boolean;
	currentApp: string | null;
	taskCompleted: boolean;
	scenarioId: string | null;
	dexUnlocked: boolean;
	togglePhone: () => void;
	closePhone: () => void;
	openApp: (appName: string) => void;
	goHome: () => void;
	completeTask: () => void;
	resetTask: () => void;
	setScenarioId: (id: string | null) => void;
	setDexUnlocked: (unlocked: boolean) => void;
}

export const useSmartphoneStore = create<SmartphoneState>((set) => ({
	isOpen: false,
	currentApp: null,
	taskCompleted: false,
	scenarioId: null,
	dexUnlocked: false,
	togglePhone: () => set((state) => ({ isOpen: !state.isOpen })),
	closePhone: () => set({ isOpen: false, currentApp: null }),
	openApp: (appName) => set({ currentApp: appName, isOpen: true }),
	goHome: () => set({ currentApp: null }),
	completeTask: () =>
		set({ taskCompleted: true, isOpen: false, currentApp: null }),
	resetTask: () => set({ taskCompleted: false, scenarioId: null }),
	setScenarioId: (id) => set({ scenarioId: id }),
	setDexUnlocked: (unlocked) => set({ dexUnlocked: unlocked }),
}));
