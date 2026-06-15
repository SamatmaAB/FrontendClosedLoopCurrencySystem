export interface PaymentRequest {
    recipientUSN: string;
    amount: number;
}

export interface PaymentResponse {
    transactionId: string;
    status: string;
    timestamp: string;
}