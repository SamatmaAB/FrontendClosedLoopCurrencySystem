import { walletApi } from "../api/walletApi";

import type { Wallet } from "../types/wallet";

import type { AppError } from "../types/error";
import { ErrorCode } from "../types/error";

export const walletService = {

    async getWallet(): Promise<Wallet> {

        try {

            const response =
                await walletApi.getWallet();

            return response.data;

        }
        catch {

            const error: AppError = {
                code: ErrorCode.WALLET_FETCH_FAILED,
                message: "Unable to fetch wallet"
            };

            throw error;

        }

    }

};