import { create } from 'zustand';

interface SmartphoneState {
	isOpen: boolean;
	currentApp: string | null; // null = Ekran główny (Pulpit)
	taskCompleted: boolean;
	togglePhone: () => void;
	closePhone: () => void;
	openApp: (appName: string) => void;
	goHome: () => void;
	completeTask: () => void;
	resetTask: () => void;
}

export const useSmartphoneStore = create<SmartphoneState>((set) => ({
	isOpen: false,
	currentApp: null,
	taskCompleted: false,
	togglePhone: () => set((state) => ({ isOpen: !state.isOpen })),
	closePhone: () => set({ isOpen: false, currentApp: null }), // Zamknięcie tel. wraca na pulpit
	openApp: (appName) => set({ currentApp: appName }),
	goHome: () => set({ currentApp: null }),
	completeTask: () =>
		set({ taskCompleted: true, isOpen: false, currentApp: null }),
	resetTask: () => set({ taskCompleted: false }),
}));
