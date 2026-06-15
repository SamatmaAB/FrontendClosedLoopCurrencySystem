import { useState } from "react";

import { paymentService } from "../services/paymentService";

import type {
    PaymentRequest,
    PaymentResponse
} from "../types/payment";

import type { AppError } from "../types/error";
import { ErrorCode } from "../types/error";

export function usePayment() {

    const [loading, setLoading] =
        useState(false);

    const [error, setError] =
        useState<AppError | null>(null);

    const [success, setSuccess] =
        useState(false);

    async function makePayment(
        request: PaymentRequest
    ): Promise<PaymentResponse | undefined> {

        setLoading(true);
        setError(null);
        setSuccess(false);

        try {

            const response =
                await paymentService.makePayment(
                    request
                );

            setSuccess(true);

            return response;

        }
        catch {

            setError({
                code: ErrorCode.NETWORK_ERROR,
                message: "Payment failed"
            });

        }
        finally {

            setLoading(false);

        }

    }

    return {
        loading,
        error,
        success,
        makePayment
    };

}