import { useState } from "react";

import { eventService }
    from "../services/eventService";

import type { Event }
    from "../types/event";

import type { AppError } from "../types/error";
import { ErrorCode } from "../types/error";

export function useEvents() {

    const [events, setEvents] =
        useState<Event[]>([]);

    const [loading, setLoading] =
        useState(false);

    const [error, setError] =
        useState<AppError | null>(null);

    async function refreshEvents() {

        setLoading(true);
        setError(null);

        try {

            const data =
                await eventService.getEvents();

            setEvents(data);

        }
        catch {

            setError({
                code: ErrorCode.EVENT_FETCH_FAILED,
                message: "Unable to fetch events"
            });

        }
        finally {

            setLoading(false);

        }

    }

    async function registerForEvent(
        eventId: string
    ) {

        try {

            await eventService.registerForEvent(
                eventId
            );

        }
        catch {

            setError({
                code: ErrorCode.EVENT_REGISTRATION_FAILED,
                message: "Failed to register for event"
            });

        }

    }

    return {
        events,
        loading,
        error,
        refreshEvents,
        registerForEvent
    };

}