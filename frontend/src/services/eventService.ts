import {
    eventsApi
}
from "../api/eventsApi";

import type {
    Event
}
from "../types/event";

import type {
    AppError
}
from "../types/error";

import {
    ErrorCode
}
from "../types/error";

export const eventService = {

    async getEvents():
        Promise<Event[]> {

        try {

            const response =
                await eventsApi
                    .getEvents();

            return response.data;

        }
        catch {

            const error: AppError = {

                code:
                    ErrorCode.EVENT_FETCH_FAILED,

                message:
                    "Unable to fetch events"

            };

            throw error;

        }

    },

    async registerForEvent(
        eventId: string
    ): Promise<void> {

        try {

            await eventsApi
                .registerForEvent(
                    eventId
                );

        }
        catch {

            const error: AppError = {

                code:
                    ErrorCode.EVENT_REGISTRATION_FAILED,

                message:
                    "Failed to register for event"

            };

            throw error;

        }

    }

};