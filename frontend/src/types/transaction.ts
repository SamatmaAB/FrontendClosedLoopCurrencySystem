export interface Transaction {
    transactionId: string;
    senderUSN: string;
    receiverUSN: string;
    amount: number;
    transactionType: string;
    status: string;
    createdAt: string;
}