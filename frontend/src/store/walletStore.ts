import { create } from "zustand";
import type { Wallet } from "../types/wallet";

interface WalletState {
    wallet: Wallet | null;

    setWallet: (
        wallet: Wallet | null
    ) => void;
}

export const useWalletStore =
    create<WalletState>((set) => ({
        wallet: null,

        setWallet: (wallet) =>
            set({
                wallet
            })
    }));