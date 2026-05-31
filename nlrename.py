#!/usr/bin/env python3
"""
Natural Language File Renamer (nlrename)

A CLI tool to rename files using natural language patterns like:
- "today's date + original name"
- "lowercase"
- "uppercase"
- "replace foo with bar"
- "prepend project_"
- "append _backup"

Usage:
  nlrename.py <directory> <pattern> [--dry-run]

Examples:
  nlrename.py ./photos "today's date + original name"
  nlrename.py ./docs "lowercase"
  nlrename.py ./files "replace draft with final"
"""

import os
import re
import argparse
from datetime import datetime
from typing import List, Tuple, Callable


def parse_pattern(pattern: str) -> Tuple[Callable[[str, str], str], dict]:
    """Parse natural language pattern into a transformation function and kwargs."""
    pattern = pattern.lower().strip()
    
    # Date patterns
    if "today's date" in pattern:
        date_format = "%Y-%m-%d"
        if "ddmmyyyy" in pattern:
            date_format = "%d-%m-%Y"
        elif "mmddyyyy" in pattern:
            date_format = "%m-%d-%Y"
        elif "yyyymmdd" in pattern:
            date_format = "%Y%m%d"
        
        def transform(name: str, ext: str) -> str:
            today = datetime.now().strftime(date_format)
            if "original name" in pattern:
                return f"{today}_{name}"
            elif "prepend" in pattern:
                return f"{today}_{name}"
            elif "append" in pattern:
                return f"{name}_{today}"
            return f"{today}_{name}"
        return transform, {}
    
    # Case transformations
    elif pattern == "lowercase":
        def transform(name: str, ext: str) -> str:
            return name.lower() + ext.lower()
        return transform, {}
    
    elif pattern == "uppercase":
        def transform(name: str, ext: str) -> str:
            return name.upper() + ext.upper()
        return transform, {}
    
    # Replace patterns
    elif pattern.startswith("replace ") and " with " in pattern:
        parts = re.split(r"replace | with ", pattern, flags=re.IGNORECASE, maxsplit=2)
        old = parts[1].strip()
        new = parts[2].strip()
        def transform(name: str, ext: str) -> str:
            return re.sub(re.escape(old), new, name, flags=re.IGNORECASE) + ext
        return transform, {}
    
    # Prepend/append
    elif pattern.startswith("prepend "):
        prefix = pattern.replace("prepend ", "").strip()
        def transform(name: str, ext: str) -> str:
            return f"{prefix}{name}"
        return transform, {}
    
    elif pattern.startswith("append "):
        suffix = pattern.replace("append ", "").strip()
        def transform(name: str, ext: str) -> str:
            return f"{name}{suffix}"
        return transform, {}
    
    # Default: no transformation
    else:
        def transform(name: str, ext: str) -> str:
            return name
        return transform, {}


def rename_files(directory: str, pattern: str, dry_run: bool = False) -> List[Tuple[str, str]]:
    """Rename files in directory using the natural language pattern."""
    transform, kwargs = parse_pattern(pattern)
    renamed = []
    
    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        if os.path.isdir(filepath):
            continue
        
        name, ext = os.path.splitext(filename)
        new_name = transform(name, ext) + ext
        new_filepath = os.path.join(directory, new_name)
        
        if dry_run:
            print(f"[DRY RUN] {filename} -> {new_name}")
        else:
            os.rename(filepath, new_filepath)
            print(f"Renamed: {filename} -> {new_name}")
        
        renamed.append((filename, new_name))
    
    return renamed


def main():
    parser = argparse.ArgumentParser(description="Natural Language File Renamer")
    parser.add_argument("directory", help="Directory containing files to rename")
    parser.add_argument("pattern", help="Natural language pattern (e.g., 'today's date + original name')")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without renaming")
    args = parser.parse_args()
    
    if not os.path.isdir(args.directory):
        print(f"Error: Directory '{args.directory}' does not exist.")
        return
    
    rename_files(args.directory, args.pattern, args.dry_run)


if __name__ == "__main__":
    main()