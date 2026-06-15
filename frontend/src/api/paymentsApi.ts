import { axiosClient } from "./axiosClient";
import { API_ENDPOINTS } from "../constants/apiEndpoints";
import type { PaymentRequest } from "../types/payment";

export const paymentsApi = {

    createPayment(
        request: PaymentRequest
    ) {
        return axiosClient.post(
            API_ENDPOINTS.PAYMENT,
            request
        );
    }

};