---
name: data-structures
description: Standards for choosing between classes, dataclasses, schemas, enums, and dicts for in-code data (not Django models). Use when shaping data passed between functions or services.
---

# Data structures

For every structure you add or substantially rewrite, these standards win over conflicting patterns in the surrounding code. Django model design is out of scope here.

## Typed structure: the default

Data that is passed between functions or services, reused, or read in more than one place gets a typed structure with dot-notation access:

- **Ninja `Schema`** at API boundaries (request and response bodies).
- **Class** for internal data: computed results, export records, anything crossing a view-to-template boundary, and the bedrock structures of a module. `@dataclass` or plain class are equally fine; `@dataclass` saves boilerplate when the structure is mostly fields.
- **`str` Enum** for any fixed set of choices.

## Dicts: the exceptions

A dict fits only these cases:

- **Registries and config maps**: a mapping from a key to its configuration (example: `SECTION_REGISTRY`).
- **Final-consumer data**: dynamic data built for one terminal reader.
- **Display-only data, snapshots** that must outlive their source, **small option bags, error lists**.

Every key in a dict is set where the dict is created. Data that needs a new key later needs a typed structure instead.

## Example

```python
class PageOrientation(str, Enum):
    LANDSCAPE = "landscape"
    PORTRAIT = "portrait"


class PDFReportRequest(Schema):  # API boundary
    sections: list[PDFSection]
    orientation: PageOrientation | None = None


@dataclass
class Section:  # internal, passed between build stages
    definition: SectionDefinition
    config: SectionConfig


SECTION_REGISTRY = {  # registry: key → configuration
    "floorplan": {"config_cls": FloorplanConfig, "builder": build_floorplan},
    "photos": {"config_cls": PhotosConfig, "builder": build_photos},
}
```
