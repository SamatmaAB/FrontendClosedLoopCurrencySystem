import { useState } from "react";

import { walletService } from "../services/walletService";

import { useWalletStore } from "../store/walletStore";

import type { AppError } from "../types/error";
import { ErrorCode } from "../types/error";

export function useWallet() {

    const [loading, setLoading] =
        useState(false);

    const [error, setError] =
        useState<AppError | null>(null);

    const wallet =
        useWalletStore(
            state => state.wallet
        );

    const setWallet =
        useWalletStore(
            state => state.setWallet
        );

    async function refreshBalance() {

        setLoading(true);
        setError(null);

        try {

            const walletData =
                await walletService.getWallet();

            setWallet(walletData);

        }
        catch {

            setError({
                code: ErrorCode.WALLET_FETCH_FAILED,
                message: "Unable to fetch wallet"
            });

        }
        finally {

            setLoading(false);

        }

    }

    return {
        wallet,
        loading,
        error,
        refreshBalance
    };

}