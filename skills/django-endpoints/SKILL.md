---
name: django-endpoints
description: Structure standards for Django and Django Ninja endpoints. Use when writing, restructuring, or reviewing an API endpoint or view.
---

# Django endpoints

For every endpoint you add or substantially rewrite, these standards win over conflicting patterns in the surrounding code. An endpoint is a **main** function in the `python-functions` sense: explicit steps, one short conceptual comment per step.

## Steps, in order

1. **Pre-steps**: resolve whatever the permission check needs: the requesting user, the token or client, the target entity (`get_object_or_404`). Log the request with non-sensitive identifiers (user id, endpoint, target id).
2. **Permission**: an explicit call to a permission service or function, raising `HttpError(403, ...)` on failure. This step lives in the endpoint, never inside the service that does the work.
3. **Work**: call the services that perform the operation.
4. **Response**: shape and return the result. Shaping that grows beyond a few lines belongs in a service helper.

## Docstring

Endpoint docstrings feed the generated API docs, so they carry inputs and outputs (unlike other code notes):

- One-line summary, then a sentence of essential behaviour if needed.
- `Response codes:`: every code in the router's `response` dict, each with its trigger.
- `Path parameters:` and `Query parameters:`: each with a short meaning.

Every documented response code gets a test that triggers it (see `testing`).

## Example

```python
@router.get(
    "/reports/{report_uuid}/export/",
    url_name="export_report",
    response={200: EmptySchema, 403: ErrorSchema, 404: ErrorSchema},
)
def export_report(
    request,
    report_uuid: UUID,
    measurement_unit: MeasurementUnit = Query(MeasurementUnit.INCHES, alias="measurementUnit"),
) -> HttpResponse:
    """Stream an exported file for a report.

    Response codes:
    * 200 OK - Returns the export file attached.
    * 403 Forbidden - User does not have access to the report's project.
    * 404 Not Found - Report not found.

    Path parameters:
    * report_uuid - The `Report.uuid` to export.

    Query parameters:
    * measurement_unit - Units used in the export.
    """

    # Resolve the requester and the target report.
    user: User = request.auth
    logger.info("Report export requested by user(%s) for report(%s)", user.pk, report_uuid)
    report = get_object_or_404(Report.objects.select_related("project"), uuid=report_uuid)

    # Confirm the requester may access the report.
    if not ProjectService.is_access_allowed(report.project, user):
        raise HttpError(403, "User does not have access to this report.")

    # Generate the export.
    exporter = ReportExportService(report=report, measurement_unit=measurement_unit)
    data = exporter.generate().getvalue()

    # Return the file as an attachment.
    response = HttpResponse(data, content_type=exporter.content_type)
    response["Content-Disposition"] = f'attachment; filename="{exporter.filename}"'
    return response
```
