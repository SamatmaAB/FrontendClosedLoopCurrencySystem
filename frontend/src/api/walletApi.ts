import { axiosClient } from "./axiosClient";
import { API_ENDPOINTS } from "../constants/apiEndpoints";

export const walletApi = {

    getWallet() {
        return axiosClient.get(
            API_ENDPOINTS.WALLET
        );
    }

};