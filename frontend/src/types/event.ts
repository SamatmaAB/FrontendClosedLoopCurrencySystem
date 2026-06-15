export interface Event {
    id: string;
    title: string;
    description: string;
    venue: string;
    rewardPool: number;
    startTime: string;
    endTime: string;
    status: string;
}

export interface EventParticipation {
    id: string;
    eventId: string;
    userId: string;
    attendanceStatus: string;
    rewardStatus: string;
}