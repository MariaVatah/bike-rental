class InvalidTransition(Exception):
    """Raised when a state transition is not allowed."""


STATES = {
    "Requested",
    "Active",
    "Completed",
    "Cancelled",
}


def transition(
    current_state,
    event,
    bicycle_available=None,
    duplicate=False,
):
    """Return the next rental state for the given event."""

    if current_state not in STATES:
        raise ValueError(f"Unknown state: {current_state}")

    if current_state == "Requested":
        if event == "paymentConfirmed":
            if bicycle_available is None:
                raise ValueError(
                    "Bicycle availability must be provided."
                )

            if bicycle_available:
                return "Active"

            return "Cancelled"

        if event == "paymentDeclined":
            return "Cancelled"

        if event == "timeout":
            return "Cancelled"

    elif current_state == "Active":
        if event == "bicycleReturned":
            return "Completed"

        if event == "paymentConfirmed" and duplicate:
            return "Active"

    raise InvalidTransition(
        f"Event '{event}' is not allowed in state '{current_state}'."
    )