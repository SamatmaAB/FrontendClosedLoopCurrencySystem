import { useState } from "react";

import { authService } from "../services/authService";

import { useAuthStore } from "../store/authStore";
import { useUserStore } from "../store/userStore";

import type { AppError } from "../types/error";
import { ErrorCode } from "../types/error";

export function useAuth() {

    const [loading, setLoading] =
        useState(false);

    const [error, setError] =
        useState<AppError | null>(null);

    const user =
        useUserStore(
            state => state.user
        );

    const setUser =
        useUserStore(
            state => state.setUser
        );

    const setAuthenticated =
        useAuthStore(
            state => state.setAuthenticated
        );

    async function login(
        email: string,
        password: string
    ) {

        setLoading(true);
        setError(null);

        try {

            const response =
                await authService.login(
                    email,
                    password
                );

            setUser(response.user);

            setAuthenticated(true);

        }
        catch {

            setError({
                code: ErrorCode.LOGIN_FAILED,
                message: "Login failed"
            });

        }
        finally {

            setLoading(false);

        }

    }

    function logout() {

        setUser(null);

        setAuthenticated(false);

    }

    return {
        user,
        loading,
        error,
        login,
        logout
    };

}