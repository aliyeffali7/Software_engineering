from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdmin
from core.errors import RuleError

from . import rules, services


def months_param(request, default):
    raw = request.query_params.get("months", str(default))
    try:
        return int(raw)
    except ValueError as exc:
        raise RuleError("R10", "Ay sayı tam ədəd olmalıdır.") from exc


def as_text(items):
    """Decimals go out as strings, like everywhere else in the API."""
    return [
        {k: (str(v) if isinstance(v, rules.Decimal) else v) for k, v in i.items()} for i in items
    ]


class MonthlyReportView(APIView):
    """US-13. Revenue, profit, collected money and order count per month."""

    permission_classes = [IsAdmin]

    def get(self, request):
        keys, since, rows = services.build(months_param(request, 6))
        data = rules.monthly(rows, keys, services.collected_by_month(since))
        return Response({"months": as_text(data)})


class TopProductsReportView(APIView):
    """US-14. Best-selling parts in the period."""

    permission_classes = [IsAdmin]

    def get(self, request):
        try:
            limit = max(1, min(int(request.query_params.get("limit", 10)), 50))
        except ValueError:
            limit = 10
        _, _, rows = services.build(months_param(request, 6))
        return Response({"products": as_text(rules.top_products(rows, limit))})


class MechanicsReportView(APIView):
    """US-15. How many orders each mechanic completed in the period."""

    permission_classes = [IsAdmin]

    def get(self, request):
        _, _, rows = services.build(months_param(request, 1))
        return Response({"mechanics": as_text(rules.mechanics(rows))})
