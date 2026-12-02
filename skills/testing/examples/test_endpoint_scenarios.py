"""Scenario tests for the report export endpoint.

Each test is one scenario: a request under a condition, and the outcome the
caller sees. Together they cover every documented response code.
"""

import uuid

import pytest
from ninja.testing import TestClient

from apps.reports.api import router
from apps.reports.models import ExportLog
from apps.reports.tests.factories import ReportFactory
from apps.companies.tests.factories import CompanyFactory

pytestmark = pytest.mark.django_db


class TestExportReport:
    client = TestClient(router)

    # 200: success path

    def test_export_report_owner_returns_file(self, user, auth_headers):
        report = ReportFactory(project__company=user.company)

        response = self.client.get(f"/reports/{report.uuid}/export/", headers=auth_headers)

        assert response.status_code == 200
        assert response["Content-Disposition"].startswith("attachment;")
        assert ExportLog.objects.filter(report=report, user=user).count() == 1

    def test_export_report_metric_unit_converts_measurements(self, user, auth_headers):
        report = ReportFactory(project__company=user.company, width_inches=100)

        response = self.client.get(
            f"/reports/{report.uuid}/export/?measurementUnit=millimeters",
            headers=auth_headers,
        )

        assert response.status_code == 200
        assert b"2540" in response.content

    # 403: same input, changed condition (the requester lacks access)

    def test_export_report_other_company_returns_403(self, user, auth_headers):
        report = ReportFactory(project__company=CompanyFactory())

        response = self.client.get(f"/reports/{report.uuid}/export/", headers=auth_headers)

        assert response.status_code == 403
        assert response.json()["detail"] == "User does not have access to this report."
        assert ExportLog.objects.count() == 0

    # 404: the target does not exist

    def test_export_report_unknown_uuid_returns_404(self, auth_headers):
        response = self.client.get(f"/reports/{uuid.uuid4()}/export/", headers=auth_headers)

        assert response.status_code == 404

    # 422: input changed to something invalid

    def test_export_report_invalid_unit_returns_422(self, user, auth_headers):
        report = ReportFactory(project__company=user.company)

        response = self.client.get(
            f"/reports/{report.uuid}/export/?measurementUnit=furlongs",
            headers=auth_headers,
        )

        assert response.status_code == 422
        assert ExportLog.objects.count() == 0
