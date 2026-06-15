import { authApi } from "../api/authApi";

import type { LoginResponse } from "../types/auth";

import type { AppError } from "../types/error";
import { ErrorCode } from "../types/error";

export const authService = {

    async login(
        email: string,
        password: string
    ): Promise<LoginResponse> {

        try {

            const response =
                await authApi.login(
                    email,
                    password
                );

            return response.data;

        }
        catch {

            const error: AppError = {
                code: ErrorCode.LOGIN_FAILED,
                message: "Login failed"
            };

            throw error;

        }

    }

};