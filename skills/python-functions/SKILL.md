---
name: python-functions
description: Function and method structure standards for Python. Use when writing, restructuring, or reviewing Python functions, service classes, or handlers.
---

# Python functions

For every function you add or substantially rewrite, these standards win over conflicting patterns in the surrounding code. Code the ticket does not touch stays as it is unless the ticket's **Refactor Scope** names it.

Code follows the Zen of Python. The rules below are how this codebase applies *explicit is better than implicit*, *flat is better than nested*, and *readability counts*.

## Levels

A feature big enough to need hundreds of lines is chunked into steps behind one conceptual **main** function. Decide each function's level before writing it:

- **Main**: the entry point of a service, workflow, or endpoint. It reads as a short, explicit list of steps, so a reader grasps the whole flow in seconds. Each step is usually one call to a sub-function (or a few lines), under one concise comment stating what the step achieves in conceptual terms, generic enough to survive implementation changes. Verbosity beats cleverness here.
- **Sub-function**: called by main, does the whole of one step. It may call helpers.
- **Helper**: called by a sub-function, holds its logic inline. A helper calls library and stdlib code, not other custom helpers.

Depth stops at main → sub → helper. Small functions outside such a feature have no level; they follow the extraction rule below.

Public vs private (`_name`) is independent of level: shared helpers are public, single-use ones private. When single use functionality expands to multiple places, promote it to a shared helper and make it public.

### Example

```
PDFBuilder.generate                  main: one commented line per step
├── _validate_sections               sub-function
├── _build_sections                  sub-function
│   └── _resolve_inherited_settings  helper: logic inline, calls no custom helpers
├── _render_sections                 sub-function
└── _write_response                  sub-function
```

```python
class PDFBuilder:
    def generate(self, report_request: PDFReportRequest) -> HttpResponse:  # main
        """Generate a PDF report from the requested sections."""

        # Reject requests for unknown or conflicting sections.
        self._validate_sections(report_request)

        # Resolve each requested section into its definition and settings.
        sections = self._build_sections(report_request)

        # Render every section into page content.
        pages = self._render_sections(sections)

        # Write the pages into a PDF file response.
        return self._write_response(pages)

    def _build_sections(self, report_request: PDFReportRequest) -> list[Section]:  # sub-function
        """Build a list of sections from the report request."""
        sections = []
        for section in report_request.sections:
            definition = SectionDefinition(**SECTION_REGISTRY[section.type])
            config = definition.config_cls(**section.config)
            self._resolve_inherited_settings(config, definition, report_request)
            sections.append(Section(definition=definition, config=config))
        return sections

    def _resolve_inherited_settings(  # helper
        self,
        config: SectionConfig,
        definition: SectionDefinition,
        report_request: PDFReportRequest,
    ) -> None:
        """Fill the settings a section inherits rather than declares."""
        if config.orientation is None:
            config.orientation = (
                report_request.orientation
                or definition.default_orientation
                or PageOrientation.PORTRAIT
            )
        if config.measurement_unit is None:
            config.measurement_unit = report_request.measurement_unit or self.measurement_unit
```

If `_resolve_inherited_settings` wanted a `_pick_orientation` helper of its own, that would be a fourth level: its logic stays inline in `_resolve_inherited_settings`, as above.

## Extraction

Keep a block inline in the higher-level function unless it is roughly 20+ lines or used in more than one place. A 10–30 line helper with its logic inline is preferable to a chain of tiny functions the reader must trace.

The `_build_sections` sub-function above, fragmented into a chain to trace:

```python
def _build_sections(self, report_request: PDFReportRequest) -> list[Section]:
    return [self._build_section(section, report_request) for section in report_request.sections]

def _build_section(self, section: PDFSection, report_request: PDFReportRequest) -> Section:
    definition = self._lookup_definition(section.type)
    config = self._build_config(definition, section)
    self._resolve_inherited_settings(config, definition, report_request)
    return Section(definition=definition, config=config)

def _lookup_definition(self, section_type: str) -> SectionDefinition:
    return SectionDefinition(**SECTION_REGISTRY[section_type])

def _build_config(self, definition: SectionDefinition, section: PDFSection) -> SectionConfig:
    return definition.config_cls(**section.config)
```

## Departures

Depth and extraction are strong defaults, not absolutes. When following one would make the code harder to read, depart from it and record the departure with its reason: in the plan's **Standards departures** list during `/build-this`, otherwise in your reply.

## Single responsibility over DRY

Each function and service does one job and trusts its caller for the rest: a service that exports a report assumes the report is already retrieved and authorized. When the choice is between repeating a few lines across callers and giving a shared function a second job, repeat the lines.

Retrieval, permission checks, and other gatekeeping steps stay visible in the caller (the endpoint or main function), never inside the service doing the work. Repeat a gatekeeping step across callers rather than hide it in a shared service: a hidden check silently disappears when someone edits the service, and callers that already checked end up checking twice.

## Nested definitions

Define functions at module or class level. Nest a function only when you need a closure for what closures solve (captured state for a callback or decorator).

## Typing

Type every argument and return value in new or rewritten code, including `-> None`. Use builtin generics and unions: `list[Section]`, `Config | None`. Retrofitting types onto untouched code is a refactor decision, not part of the ticket.
