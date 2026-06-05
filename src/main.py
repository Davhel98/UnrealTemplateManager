#!/usr/bin/env python3

import json
import sys
from pathlib import Path


def _package_json() -> Path:
    base = Path(sys._MEIPASS) if hasattr(sys, '_MEIPASS') else Path(__file__).parent.parent
    return base / 'package.json'


def load_package_info() -> tuple[str, str]:
    try:
        data = json.loads(_package_json().read_text(encoding='utf-8'))
        return data.get('name', ''), data.get('version', '')
    except Exception:
        return '', ''


def exit_error(*lines: str) -> None:
    for line in lines:
        print(line)
    input("\nPress Enter to exit...")
    sys.exit(1)


def find_uproject(start: Path) -> tuple[Path, Path] | None:
    """Search start then its parent for a .uproject file. Returns (uproject, project_root)."""
    for directory in (start, start.parent):
        for entry in directory.iterdir():
            if entry.is_file() and entry.suffix == '.uproject':
                return entry, directory
        if directory == directory.parent:
            break
    return None


def get_module_name(uproject_path: Path) -> str:
    with open(uproject_path, encoding='utf-8-sig') as f:
        data = json.load(f)
    modules = data.get('Modules', [])
    if modules:
        return modules[0]['Name']
    return uproject_path.stem


def find_templates(templates_dir: Path) -> list[str]:
    names: set[str] = set()
    for f in templates_dir.iterdir():
        if not f.is_file():
            continue
        name = f.name
        if name.endswith('.h.template'):
            names.add(name[: -len('.h.template')])
        elif name.endswith('.cpp.template'):
            names.add(name[: -len('.cpp.template')])
    return sorted(names)


def list_selectable_dirs(pub_root: Path) -> list[tuple[Path, Path]]:
    """Return (abs_pub_dir, rel_from_pub_root) for each existing dir that has a matching Private sibling."""
    priv_root = pub_root.parent / 'Private'
    candidates = [pub_root] + sorted(d for d in pub_root.rglob('*') if d.is_dir())
    return [
        (d, d.relative_to(pub_root))
        for d in candidates
        if (priv_root / d.relative_to(pub_root)).is_dir()
    ]


def fill_template(content: str, replacements: dict[str, str]) -> str:
    for key, value in replacements.items():
        content = content.replace(key, value)
    return content


def prompt_nonempty(message: str) -> str:
    while True:
        value = input(message).strip()
        if value:
            return value
        print("  Input cannot be empty.")


def main() -> None:
    name, version = load_package_info()
    if name and version:
        print(f"{name} v{version}")
        print()

    cwd = Path.cwd()

    result = find_uproject(cwd)
    if result is None:
        exit_error(
            "Error: No .uproject file found in the current directory or its parent.",
            "Please execute this application from the root of an Unreal Engine project directory.",
        )
    uproject, project_root = result

    module_name = get_module_name(uproject)
    api_macro = f"{module_name.upper()}_API"

    print(f"Project : {uproject.stem}")
    print(f"Module  : {module_name}")
    print()

    # PyInstaller extracts bundled data to sys._MEIPASS at runtime
    if hasattr(sys, '_MEIPASS'):
        templates_dir = Path(sys._MEIPASS) / 'templates'
    else:
        templates_dir = Path(__file__).parent.parent / 'templates'
    if not templates_dir.is_dir():
        exit_error(f"Error: Templates directory not found at '{templates_dir}'.")

    template_names = find_templates(templates_dir)
    if not template_names:
        exit_error("Error: No templates found in the templates directory.")

    print("Available templates:")
    for i, name in enumerate(template_names, 1):
        print(f"  {i}. {name}")
    print()

    while True:
        raw = input(f"Select a template [1-{len(template_names)}]: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(template_names):
            selected = template_names[int(raw) - 1]
            break
        print(f"  Please enter a number between 1 and {len(template_names)}.")
    print()

    class_name = prompt_nonempty("Class name (without Unreal prefix, e.g. MyTask): ")
    print()

    pub_root = project_root / 'Source' / module_name / 'Public'
    if not pub_root.is_dir():
        exit_error(f"Error: Could not find 'Source/{module_name}/Public' in this project.")

    selectable = list_selectable_dirs(pub_root)
    if not selectable:
        exit_error(
            f"Error: No subdirectories with a matching Private counterpart found under Source/{module_name}/Public/."
        )

    print("Select destination directory (Public):")
    for i, (_, rel) in enumerate(selectable):
        label = str(rel).replace('\\', '/') if str(rel) != '.' else '(root)'
        print(f"  {i + 1}. {label}")
    print()

    while True:
        raw = input(f"Select directory [1-{len(selectable)}]: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(selectable):
            pub_dir, rel = selectable[int(raw) - 1]
            break
        print(f"  Please enter a number between 1 and {len(selectable)}.")
    print()

    priv_dir = pub_root.parent / 'Private' / rel

    rel_str = str(rel).replace('\\', '/')
    include_path = f"{class_name}.h" if rel_str == '.' else f"{rel_str}/{class_name}.h"
    include_directive = f'#include "{include_path}"'

    replacements = {
        '$UNPREFIXED_CLASS_NAME$': class_name,
        '$CLASS_MODULE_API_MACRO$': f'{api_macro} ',
        '${NAME}': class_name,
        '%MY_HEADER_INCLUDE_DIRECTIVE%': include_directive,
        '%ADDITIONAL_INCLUDE_DIRECTIVES%': '',
    }

    h_out = pub_dir / f"{class_name}.h"
    cpp_out = priv_dir / f"{class_name}.cpp"

    print(f"Header : {h_out.relative_to(project_root)}")
    print(f"Source : {cpp_out.relative_to(project_root)}")
    print()

    confirm = input("Proceed? [Y/n]: ").strip().lower()
    if confirm in ('n', 'no'):
        print("Aborted.")
        sys.exit(0)
    print()

    h_template = templates_dir / f"{selected}.h.template"
    cpp_template = templates_dir / f"{selected}.cpp.template"

    if h_template.is_file():
        content = fill_template(h_template.read_text(encoding='utf-8'), replacements)
        h_out.write_text(content, encoding='utf-8')
        print(f"Created: {h_out.relative_to(project_root)}")

    if cpp_template.is_file():
        content = fill_template(cpp_template.read_text(encoding='utf-8'), replacements)
        cpp_out.write_text(content, encoding='utf-8')
        print(f"Created: {cpp_out.relative_to(project_root)}")

    print("\nDone.")


if __name__ == '__main__':
    main()
