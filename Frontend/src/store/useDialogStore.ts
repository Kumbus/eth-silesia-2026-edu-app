import { create } from 'zustand';

interface DialogState {
	isOpen: boolean;
	messages: string[];
	currentIndex: number;
	characterName: string;
	showDialog: (messages: string[], characterName?: string) => void;
	advanceDialog: () => void;
	hideDialog: () => void;
}

export const useDialogStore = create<DialogState>((set) => ({
	isOpen: false,
	messages: [],
	currentIndex: 0,
	characterName: 'ETH Syrenka',

	showDialog: (messages, characterName = 'ETH Syrenka') =>
		set({ isOpen: true, messages, currentIndex: 0, characterName }),

	advanceDialog: () =>
		set((state) => {
			if (state.currentIndex + 1 < state.messages.length) {
				return { currentIndex: state.currentIndex + 1 };
			}
			return { isOpen: false, messages: [], currentIndex: 0 };
		}),

	hideDialog: () => set({ isOpen: false, messages: [], currentIndex: 0 }),
}));
