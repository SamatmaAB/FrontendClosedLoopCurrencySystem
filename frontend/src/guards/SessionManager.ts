import { tokenManager } from "./TokenManager";
import { useAuthStore } from "../store/authStore";
import { useUserStore } from "../store/userStore";

export const sessionManager = {

    clearSession() {

        tokenManager.clearAccessToken();

        useAuthStore
            .getState()
            .setAuthenticated(false);

        useUserStore
            .getState()
            .setUser(null);

    }

};