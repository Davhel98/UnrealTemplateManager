# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a template library for generating Unreal Engine StateTree Task C++ boilerplate. It contains no compiled code, build system, or tests — it is a collection of text templates consumed by a code generation workflow.

## Building

Run from the repo root — requires Python and pip on `PATH`:

```
build.bat
```

Produces `dist\UnrealTemplateManager.exe` (single-file, templates bundled). Build artifacts land in `build\` and are ignored by the output exe. Uses PyInstaller; installs it automatically if missing.

## Running the App

`src/main.py` is a Python 3.10+ console app. Run it from the **root of a target Unreal Engine project**:

```
python path/to/UnrealTemplateManager/src/main.py
```

Or use the built exe directly from an Unreal project root:

```
path\to\dist\UnrealTemplateManager.exe
```

It will error if the current directory contains no `.uproject` file.

## Repository Structure

- `templates/` — Template files with placeholder tokens
  - `StateTreeTask.h.template` — Header for a new StateTree task struct
  - `StateTreeTask.cpp.template` — Implementation stub for the three lifecycle methods
- `src/main.py` — Interactive code-generation CLI

## Template Placeholder Conventions

Templates use two distinct placeholder formats:

| Format | Example | Used in |
|--------|---------|---------|
| `$VARIABLE$` | `$UNPREFIXED_CLASS_NAME$`, `$CLASS_MODULE_API_MACRO$` | Both `.h` and `.cpp` templates |
| `%VARIABLE%` | `%MY_HEADER_INCLUDE_DIRECTIVE%`, `%ADDITIONAL_INCLUDE_DIRECTIVES%` | `.cpp` template only |

When adding new placeholders, follow the format already present in the file being edited.

## StateTree Task Architecture

Each generated task pair (`FMyTask` / `FMyTaskInstanceData`) follows Unreal's StateTree pattern:

- **`FMyTaskInstanceData`** (USTRUCT) — holds per-instance mutable state; populated by the StateTree runtime via `GetInstanceDataType()`.
- **`FMyTask`** (USTRUCT, inherits `FStateTreeTaskCommonBase`) — stateless task logic; accesses instance data through `FStateTreeExecutionContext`.
- **Lifecycle methods** — `EnterState`, `Tick`, `ExitState` all receive a `FStateTreeExecutionContext` and return `EStateTreeRunStatus` (except `ExitState` which returns `void`).
- **Editor-only task parameters** — task-level `UPROPERTY` fields are wrapped in `#if WITH_EDITORONLY_DATA` so they appear in the StateTree editor but are stripped from builds.
