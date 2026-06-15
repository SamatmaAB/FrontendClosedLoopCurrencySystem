import { axiosClient } from "./axiosClient";
import { API_ENDPOINTS } from "../constants/apiEndpoints";

export const eventsApi = {

    getEvents() {
        return axiosClient.get(
            API_ENDPOINTS.EVENTS
        );
    },

    registerForEvent(
        eventId: string
    ) {
        return axiosClient.post(
            `${API_ENDPOINTS.EVENTS}/${eventId}/register`
        );
    }

};