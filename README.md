# Unreal Template Manager

A command-line tool that generates Unreal Engine C++ file pairs from templates. Currently supports StateTree Tasks.

## Requirements

- Python 3.10 or newer
- pip (to install PyInstaller automatically on first build)

## Building

Run from the repository root:

```
build.bat
```

This produces a single self-contained executable at `dist\UnrealTemplateManager.exe`. No Python installation is required on the machine that runs the exe.

## Usage

Copy or move `dist\UnrealTemplateManager.exe` anywhere, then run it from your Unreal Engine project's root directory (the folder containing the `.uproject` file):

```
UnrealTemplateManager.exe
```

Running from one directory inside the project root (e.g. `Source\`) also works.

The tool will guide you through four steps:

1. **Select a template** — choose from the list of available templates.
2. **Enter a class name** — provide the unprefixed name (e.g. `MyTask`, not `FMyTask`).
3. **Select a destination directory** — choose from the existing subdirectories of `Source\<Module>\Public\` that have a matching `Private` sibling. Only directories where both the header and source file can be placed are shown.
4. **Confirm** — review the output paths and press Enter to generate the files, or type `n` to abort.

### Example session

```
Unreal Template Manager v1.0.0

Project : MyGame
Module  : MyGame

Available templates:
  1. StateTreeTask

Select a template [1-1]: 1

Class name (without Unreal prefix, e.g. MyTask): ChaseTargetTask

Select destination directory (Public):
  1. (root)
  2. AI
  3. AI/Tasks

Select directory [1-3]: 3

Header : Source\MyGame\Public\AI\Tasks\ChaseTargetTask.h
Source : Source\MyGame\Private\AI\Tasks\ChaseTargetTask.cpp

Proceed? [Y/n]: Y

Created: Source\MyGame\Public\AI\Tasks\ChaseTargetTask.h
Created: Source\MyGame\Private\AI\Tasks\ChaseTargetTask.cpp

Done.
```

### Generated files

The header is placed in the selected `Public` directory. The `.cpp` is placed in the mirrored `Private` directory. Both are populated with the correct module API macro, class name, and include directive — ready to add logic to.

## Adding templates

Place a new `.h.template` and `.cpp.template` pair in the `templates\` folder (they must share the same base name, e.g. `MyTemplate.h.template` and `MyTemplate.cpp.template`). Rebuild with `build.bat` to include them in the executable.

Supported placeholder tokens:

| Token | Replaced with |
|---|---|
| `$UNPREFIXED_CLASS_NAME$` | The class name you entered |
| `$CLASS_MODULE_API_MACRO$` | `MODULENAME_API` derived from the project |
| `${NAME}` | The class name you entered |
| `%MY_HEADER_INCLUDE_DIRECTIVE%` | `#include "SubPath/ClassName.h"` |
| `%ADDITIONAL_INCLUDE_DIRECTIVES%` | *(empty — reserved for future use)* |
