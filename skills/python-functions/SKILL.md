---
name: python-functions
description: Function and method structure standards for Python. Use when writing, restructuring, or reviewing Python functions, service classes, or handlers.
---

# Python functions

For every function you add or substantially rewrite, these standards win over conflicting patterns in the surrounding code. Code the ticket does not touch stays as it is unless the ticket's **Refactor Scope** names it.

## Levels

Every function sits at one of three levels. Decide the level before writing it.

- **Main**: the entry point of a service or workflow (`generate_dxf`, `PDFBuilder.generate`). It reads as a short, explicit list of steps. Each step is one call or a few lines, with one concise comment stating what the step achieves in conceptual terms, generic enough to survive implementation changes. Verbosity beats cleverness here: a reader should grasp the whole flow in seconds.
- **Sub-function**: called by main, does the work of one step.
- **Helper**: called by a sub-function, holds its logic inline. A helper calls library and stdlib code, not other custom helpers.

Depth stops at main → sub → helper. When a helper wants its own helper, write that logic inline in the helper.

Public vs private (`_name`) is independent of level: shared helpers are public, single-use ones private. When single use functionality expands to multiple places, promote it to a shared helper and make it public.

## Extraction

Keep a block inline in the higher-level function unless it is roughly 20+ lines or used in more than one place. A 10–30 line helper with its logic inline is preferable to a chain of tiny functions the reader must trace.

## Single responsibility over DRY

Retrieval, permission checks, and other gatekeeping steps stay visible in the caller (the endpoint or main function), never inside the service doing the work. Repeat a gatekeeping step across callers rather than hide it in a shared service: a hidden check silently disappears when someone edits the service, and callers that already checked end up checking twice.

## Nested definitions

Define functions at module or class level. Nest a function only when you need a closure for what closures solve (captured state for a callback or decorator).

## Typing

Type every argument and return value in new or rewritten code, including `-> None`. Use builtin generics and unions: `list[Section]`, `Config | None`. Retrofitting types onto untouched code is a refactor decision, not part of the ticket.

## Example

```python
class DXFSpaceService:
    def generate_dxf(self) -> BytesIO:  # main
        """Generate a DXF file from the space data."""

        # Convert the space structure into drawable components.
        self.generate_components()

        # Draw the components into the DXF document.
        self.build_dxf()

        # Remove empty layers that clutter the import.
        self.cleanup_unused_layers()

        # Write the document to a binary buffer.
        buffer = BytesIO()
        self.doc.write(buffer, fmt="binary")
        buffer.seek(0)
        return buffer

    def generate_components(self) -> None:  # sub-function
        for wall in self.dxf_json.walls:
            start, end = self._correct_and_scale_points(wall.start_geometry, wall.end_geometry)
            self.walls.append((start, end))

        for obj in self.dxf_json.objects:
            self.objects.append([self._create_scaled_points(p.x, p.y) for p in obj.points])

    def _create_scaled_points(self, x: float, y: float) -> tuple[float, float]:  # helper
        """Scale a point and invert its Y axis for DXF output."""
        return (
            round(x * self.scale, 10),
            round((2 * self.center_y - y) * self.scale, 10),
        )
```
