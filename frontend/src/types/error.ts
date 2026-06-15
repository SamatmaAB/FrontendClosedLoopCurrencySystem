// types/error.ts

export const ErrorCode = {

    NETWORK_ERROR:
        "NETWORK_ERROR",

    INVALID_AMOUNT:
        "INVALID_AMOUNT",

    SELF_TRANSFER:
        "SELF_TRANSFER",

    LOGIN_FAILED:
        "LOGIN_FAILED",

    UNAUTHORIZED:
        "UNAUTHORIZED",

    WALLET_FETCH_FAILED:
        "WALLET_FETCH_FAILED",

    TRANSACTION_FETCH_FAILED:
        "TRANSACTION_FETCH_FAILED",

    EVENT_FETCH_FAILED:
        "EVENT_FETCH_FAILED",

    EVENT_REGISTRATION_FAILED:
        "EVENT_REGISTRATION_FAILED",

    UNKNOWN_ERROR:
        "UNKNOWN_ERROR"

} as const;


export type ErrorCode =
    typeof ErrorCode[
        keyof typeof ErrorCode
    ];


export interface AppError {

    code: ErrorCode;

    message: string;

}