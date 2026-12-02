---
name: code-notes
description: Standards for docstrings and comments. Use when writing or reviewing docstrings, inline comments, or module notes.
---

# Code notes

Code should explain itself through names and structure, so that no external doc or CLAUDE.md is needed to understand it. Notes fill the gap that remains, and stay true as the code changes.

## What a note says

A note states **what** the code does, in the present tense, in one or two sentences. That is the whole job.

- **Docstrings** on classes and non-trivial functions: a one-line summary, plus a sentence of essential behaviour when the summary is not enough.
- **Step comments** in main functions (see `python-functions`): one conceptual line per step.
- **Inline comments** only where a line's behaviour is non-obvious from the code itself.
- **Endpoint docstrings** additionally list response codes and parameters (see `django-endpoints`). This is the only place notes describe inputs and outputs.

## What makes a note stale

Each of these is a finding in review:

- **Rationale and history**: why it was built this way, what it replaced, which decision led here.
- **References to other code by name**: other functions, classes, files, modules. These rot on the first rename.
- **Inputs and outputs** outside endpoint docstrings: the signature and type hints carry them.
- **Restating the code**: a comment that repeats the line beneath it.

## Example

Stale:

```python
def _resolve_inherited_settings(self, config, definition, report_request) -> None:
    """Fill the settings a section inherits rather than declares.

    A value the section set itself always wins. Otherwise it takes the
    report-level value, and failing that the registry default. Resolved
    here and nowhere else, so every later reader (the page template, the
    grid, the builder) sees one answer.
    """
```

Clean:

```python
def _resolve_inherited_settings(self, config, definition, report_request) -> None:
    """Fill the settings a section inherits rather than declares.

    A value the section set itself always wins. Otherwise it takes the
    report-level value, and failing that the registry default.
    """
```
