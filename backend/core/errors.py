"""One error type for broken business rules, turned into a JSON response in one place."""

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler


class RuleError(Exception):
    """A business rule (R1–R8) was broken.

    `rule` is the rule id from docs/requirements.md, so the client and the tests
    can see exactly which rule refused the request.
    """

    def __init__(self, rule, message, http_status=status.HTTP_400_BAD_REQUEST):
        super().__init__(message)
        self.rule = rule
        self.message = message
        self.http_status = http_status


def exception_handler(exc, context):
    if isinstance(exc, RuleError):
        return Response({"rule": exc.rule, "detail": exc.message}, status=exc.http_status)
    return drf_exception_handler(exc, context)
