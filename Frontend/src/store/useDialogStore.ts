import { create } from 'zustand';

interface DialogState {
  isOpen: boolean;
  messages: string[];
  currentIndex: number;
  characterName: string;
  spriteImage?: string | null;
  showDialog: (messages: string[], characterName?: string) => void;
  advanceDialog: () => void;
  hideDialog: () => void;
  setSpriteImage: (img?: string | null) => void;
  setRandomSprite: () => void;
}

export const useDialogStore = create<DialogState>((set) => ({
  isOpen: false,
  messages: [],
  currentIndex: 0,
  characterName: 'ETH Mermaid',
  spriteImage: undefined,

  showDialog: (messages, characterName = 'ETH Mermaid') =>
    set(() => {
      const candidates = ['/images/coin-sprites/1.png', '/images/coin-sprites/2.png', '/images/coin-sprites/3.png', '/images/coin-sprites/4.png', '/images/coin-sprites/5.png', '/images/coin-sprites/6.png'];
      return { isOpen: true, messages, currentIndex: 0, characterName, spriteImage: candidates[Math.floor(Math.random() * candidates.length)] };
    }),

  advanceDialog: () =>
    set((state) => {
      if (state.currentIndex + 1 < state.messages.length) {
        const candidates = ['/images/coin-sprites/1.png', '/images/coin-sprites/2.png', '/images/coin-sprites/3.png', '/images/coin-sprites/4.png', '/images/coin-sprites/5.png', '/images/coin-sprites/6.png'];
        return { currentIndex: state.currentIndex + 1, spriteImage: candidates[Math.floor(Math.random() * candidates.length)] };
      }
      return { isOpen: false, messages: [], currentIndex: 0, spriteImage: undefined };
    }),

  hideDialog: () => set({ isOpen: false, messages: [], currentIndex: 0 }),

  setSpriteImage: (img?: string | null) => set({ spriteImage: img ?? undefined }),

  setRandomSprite: () => set(() => {
    const candidates = ['/images/coin-sprites/1.png', '/images/coin-sprites/2.png', '/images/coin-sprites/3.png', '/images/coin-sprites/4.png', '/images/coin-sprites/5.png', '/images/coin-sprites/6.png'];
    return { spriteImage: candidates[Math.floor(Math.random() * candidates.length)] };
  }),
}));
