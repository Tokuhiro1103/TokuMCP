from __future__ import annotations

import logging

logger = logging.getLogger("toku_mcp.tools")


def tool_error(message: str) -> dict:
    """
    Log the exception being handled and return a generic error to the client.

    Call this inside an `except` block. The details (exception type, message,
    file paths, stack trace) go only to the server log; the client sees just
    `message`, so internal information is not exposed.
    """
    logger.exception(message)
    return {"error": message}
