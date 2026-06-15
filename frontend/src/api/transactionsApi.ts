import { axiosClient } from "./axiosClient";
import { API_ENDPOINTS } from "../constants/apiEndpoints";

export const transactionsApi = {

    getTransactions() {
        return axiosClient.get(
            API_ENDPOINTS.TRANSACTIONS
        );
    }

};