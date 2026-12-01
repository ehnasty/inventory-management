"""
Tests for reports API endpoints (/api/reports/quarterly, /api/reports/monthly-trends).
"""
import pytest


def _orders(client, query=""):
    """Fetch orders with the same filters, used as the source of truth for report totals."""
    response = client.get(f"/api/orders{query}")
    assert response.status_code == 200
    return response.json()


class TestQuarterlyReportEndpoint:
    """Test suite for the quarterly report endpoint."""

    def test_get_quarterly_reports(self, client):
        """Test getting quarterly reports without filters."""
        response = client.get("/api/reports/quarterly")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        first = data[0]
        for field in ("quarter", "total_orders", "total_revenue", "delivered_orders",
                      "avg_order_value", "fulfillment_rate"):
            assert field in first

    def test_quarterly_sorted_and_unique(self, client):
        """Test quarters are unique and sorted."""
        quarters = [q["quarter"] for q in client.get("/api/reports/quarterly").json()]
        assert quarters == sorted(quarters)
        assert len(quarters) == len(set(quarters))

    def test_quarterly_fulfillment_rate_range(self, client):
        """Test fulfillment rate is a percentage."""
        for q in client.get("/api/reports/quarterly").json():
            assert 0 <= q["fulfillment_rate"] <= 100

    def test_quarterly_totals_match_orders(self, client):
        """Test quarterly totals add up to the raw orders."""
        data = client.get("/api/reports/quarterly").json()
        orders = _orders(client)

        assert sum(q["total_orders"] for q in data) == len(orders)
        assert abs(sum(q["total_revenue"] for q in data) - sum(o["total_value"] for o in orders)) < 0.01

    def test_quarterly_filter_all_matches_unfiltered(self, client):
        """Test that 'all' values behave like no filter (what the filter bar sends)."""
        unfiltered = client.get("/api/reports/quarterly").json()
        all_filters = client.get(
            "/api/reports/quarterly?warehouse=all&category=all&status=all&month=all"
        ).json()
        assert unfiltered == all_filters

    def test_quarterly_by_warehouse(self, client):
        """Test filtering the quarterly report by warehouse."""
        data = client.get("/api/reports/quarterly?warehouse=Tokyo").json()
        orders = _orders(client, "?warehouse=Tokyo")

        assert sum(q["total_orders"] for q in data) == len(orders)
        assert abs(sum(q["total_revenue"] for q in data) - sum(o["total_value"] for o in orders)) < 0.01

    def test_quarterly_by_category(self, client):
        """Test filtering the quarterly report by category."""
        data = client.get("/api/reports/quarterly?category=Sensors").json()
        orders = _orders(client, "?category=Sensors")

        assert sum(q["total_orders"] for q in data) == len(orders)

    def test_quarterly_by_status(self, client):
        """Test filtering by status: a Delivered-only report is 100% fulfilled."""
        data = client.get("/api/reports/quarterly?status=Delivered").json()
        assert len(data) > 0
        for q in data:
            assert q["fulfillment_rate"] == 100

    def test_quarterly_by_quarter(self, client):
        """Test the month filter accepts a quarter and returns only that quarter."""
        data = client.get("/api/reports/quarterly?month=Q2-2025").json()
        assert [q["quarter"] for q in data] == ["Q2-2025"]

    def test_quarterly_by_single_month(self, client):
        """Test a single month rolls up into exactly its own quarter."""
        data = client.get("/api/reports/quarterly?month=2025-05").json()
        assert [q["quarter"] for q in data] == ["Q2-2025"]
        assert data[0]["total_orders"] == len(_orders(client, "?month=2025-05"))

    def test_quarterly_multiple_filters(self, client):
        """Test combining filters."""
        query = "?warehouse=San Francisco&category=Power Supplies&status=Delivered"
        data = client.get(f"/api/reports/quarterly{query}").json()
        orders = _orders(client, query)

        assert sum(q["total_orders"] for q in data) == len(orders)

    def test_quarterly_no_matches_returns_empty_list(self, client):
        """Test filters that match nothing return an empty list, not an error."""
        response = client.get("/api/reports/quarterly?warehouse=Atlantis")
        assert response.status_code == 200
        assert response.json() == []


class TestMonthlyTrendsEndpoint:
    """Test suite for the monthly trends endpoint."""

    def test_get_monthly_trends(self, client):
        """Test getting monthly trends without filters."""
        response = client.get("/api/reports/monthly-trends")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        first = data[0]
        for field in ("month", "order_count", "revenue", "delivered_count"):
            assert field in first

    def test_monthly_sorted_and_unique(self, client):
        """Test months are unique, sorted, and in YYYY-MM format."""
        months = [m["month"] for m in client.get("/api/reports/monthly-trends").json()]
        assert months == sorted(months)
        assert len(months) == len(set(months))
        for month in months:
            assert len(month) == 7 and month[4] == "-"

    def test_monthly_totals_match_orders(self, client):
        """Test monthly totals add up to the raw orders."""
        data = client.get("/api/reports/monthly-trends").json()
        orders = _orders(client)

        assert sum(m["order_count"] for m in data) == len(orders)
        assert abs(sum(m["revenue"] for m in data) - sum(o["total_value"] for o in orders)) < 0.01

    def test_monthly_filter_all_matches_unfiltered(self, client):
        """Test that 'all' values behave like no filter."""
        unfiltered = client.get("/api/reports/monthly-trends").json()
        all_filters = client.get(
            "/api/reports/monthly-trends?warehouse=all&category=all&status=all&month=all"
        ).json()
        assert unfiltered == all_filters

    def test_monthly_by_warehouse(self, client):
        """Test filtering monthly trends by warehouse."""
        data = client.get("/api/reports/monthly-trends?warehouse=London").json()
        orders = _orders(client, "?warehouse=London")

        assert sum(m["order_count"] for m in data) == len(orders)
        assert abs(sum(m["revenue"] for m in data) - sum(o["total_value"] for o in orders)) < 0.01

    def test_monthly_by_category(self, client):
        """Test filtering monthly trends by category."""
        data = client.get("/api/reports/monthly-trends?category=Circuit Boards").json()
        orders = _orders(client, "?category=Circuit Boards")

        assert sum(m["order_count"] for m in data) == len(orders)

    def test_monthly_by_status(self, client):
        """Test filtering by status: every counted order is delivered."""
        data = client.get("/api/reports/monthly-trends?status=Delivered").json()
        assert len(data) > 0
        for m in data:
            assert m["delivered_count"] == m["order_count"]

    def test_monthly_by_single_month(self, client):
        """Test the month filter returns just that month."""
        data = client.get("/api/reports/monthly-trends?month=2025-03").json()
        assert [m["month"] for m in data] == ["2025-03"]

    def test_monthly_by_quarter(self, client):
        """Test the month filter accepts a quarter."""
        data = client.get("/api/reports/monthly-trends?month=Q1-2025").json()
        assert [m["month"] for m in data] == ["2025-01", "2025-02", "2025-03"]

    def test_monthly_no_matches_returns_empty_list(self, client):
        """Test filters that match nothing return an empty list, not an error."""
        response = client.get("/api/reports/monthly-trends?warehouse=Atlantis")
        assert response.status_code == 200
        assert response.json() == []
