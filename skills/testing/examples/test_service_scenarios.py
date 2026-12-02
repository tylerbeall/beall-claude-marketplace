"""Scenario tests for the PDF report builder.

The builder is driven through its main function, `generate`. Only
`convert_length` gets a direct unit test: it is a shared helper whose unit
branches are awkward to reach one by one through full report builds.
"""

import pytest

from apps.reports.pdf import PDFBuilder, PDFReportRequest, PDFSection
from apps.reports.units import MeasurementUnit, convert_length
from apps.reports.tests.factories import SpaceFactory

pytestmark = pytest.mark.django_db


class TestPDFBuilderGenerate:
    def test_generate_floorplan_section_returns_pdf(self, user):
        space = SpaceFactory(owner=user)
        request = PDFReportRequest(sections=[PDFSection(type="floorplan")])

        response = PDFBuilder(space=space, user=user).generate(request)

        assert response.status_code == 200
        assert response["Content-Type"] == "application/pdf"

    def test_generate_section_without_orientation_inherits_report_orientation(self, user):
        space = SpaceFactory(owner=user)
        request = PDFReportRequest(
            sections=[PDFSection(type="floorplan")],
            orientation="landscape",
        )
        builder = PDFBuilder(space=space, user=user)

        builder.generate(request)

        assert builder.sections[0].config.orientation == "landscape"

    def test_generate_unknown_section_type_raises_value_error(self, user):
        space = SpaceFactory(owner=user)
        request = PDFReportRequest(sections=[PDFSection(type="not_a_section")])

        with pytest.raises(ValueError, match="Unknown section type: not_a_section"):
            PDFBuilder(space=space, user=user).generate(request)


@pytest.mark.parametrize(
    ("inches", "unit", "expected"),
    [
        (12, MeasurementUnit.INCHES, "12\""),
        (14, MeasurementUnit.FEET_INCHES, "1' 2\""),
        (100, MeasurementUnit.MILLIMETERS, "2540 mm"),
        (100, MeasurementUnit.METERS, "2.54 m"),
    ],
)
def test_convert_length_formats_each_unit(inches, unit, expected):
    assert convert_length(inches, unit) == expected
