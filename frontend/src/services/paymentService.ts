import { paymentsApi }
    from "../api/paymentsApi";

import type {
    PaymentRequest,
    PaymentResponse
} from "../types/payment";

import type {
    AppError
} from "../types/error";

import {
    ErrorCode
} from "../types/error";

export const paymentService = {

    async makePayment(
        request: PaymentRequest
    ): Promise<PaymentResponse> {

        if (request.amount <= 0) {

            const error: AppError = {
                code: ErrorCode.INVALID_AMOUNT,
                message: "Amount must be positive"
            };

            throw error;

        }

        try {

            const response =
                await paymentsApi.createPayment(
                    request
                );

            return response.data;

        }
        catch {

            const error: AppError = {
                code: ErrorCode.NETWORK_ERROR,
                message: "Payment failed"
            };

            throw error;

        }

    }

};