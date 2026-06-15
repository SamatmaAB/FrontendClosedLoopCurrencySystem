import { axiosClient } from "./axiosClient";
import { API_ENDPOINTS } from "../constants/apiEndpoints";

export const authApi = {

    login(email: string, password: string) {
        return axiosClient.post(
            API_ENDPOINTS.LOGIN,
            {
                email,
                password
            }
        );
    },

    refreshToken() {
        return axiosClient.post(
            API_ENDPOINTS.REFRESH
        );
    }

};