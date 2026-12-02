---
name: naming
description: Naming standards for functions, variables, classes, models, and fields. Use when choosing or reviewing names, or confirming names agreed in a spec.
---

# Naming

## Rules

- A name reveals intent: what the thing does or holds, readable without its definition.
- Functions start with a verb: `generate_dxf`, `resolve_settings`, `is_access_allowed`.
- Booleans read as a yes/no question: `is_active`, `has_photos`, `in_3d`.
- Whole words, no abbreviations beyond universal ones (`id`, `url`, `uuid`).
- Model fields omit the model's own name: `Space.title`, not `Space.space_title`.
- Domain terms match the project's `GLOSSARY.md` exactly when one exists.

## Agreed names

Names agreed during discovery are recorded in the spec's **Naming Decisions** section (functions, variables, structures) or in `GLOSSARY.md` (models, fields, concepts). When a ticket's spec lists a name, use it verbatim. When the code you are writing needs a significant new name the spec does not settle (a new model, field, endpoint, or public service function), that is a gap to raise, not a choice to make silently.
