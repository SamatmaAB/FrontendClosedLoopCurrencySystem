import {
    transactionsApi
}
from "../api/transactionsApi";

import type {
    Transaction
}
from "../types/transaction";

import type {
    AppError
}
from "../types/error";

import {
    ErrorCode
}
from "../types/error";

export const transactionService = {

    async getTransactions():
        Promise<Transaction[]> {

        try {

            const response =
                await transactionsApi
                    .getTransactions();

            return response.data;

        }
        catch {

            const error: AppError = {

                code:
                    ErrorCode.TRANSACTION_FETCH_FAILED,

                message:
                    "Unable to fetch transactions"

            };

            throw error;

        }

    }

};