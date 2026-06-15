import { useState } from "react";

import { transactionService }
    from "../services/transactionService";

import type {
    Transaction
} from "../types/transaction";

import type { AppError } from "../types/error";
import { ErrorCode } from "../types/error";

export function useTransactions() {

    const [transactions, setTransactions] =
        useState<Transaction[]>([]);

    const [loading, setLoading] =
        useState(false);

    const [error, setError] =
        useState<AppError | null>(null);

    async function refreshTransactions() {

        setLoading(true);
        setError(null);

        try {

            const data =
                await transactionService.getTransactions();

            setTransactions(data);

        }
        catch {

            setError({
                code: ErrorCode.TRANSACTION_FETCH_FAILED,
                message: "Unable to fetch transactions"
            });

        }
        finally {

            setLoading(false);

        }

    }

    return {
        transactions,
        loading,
        error,
        refreshTransactions
    };

}