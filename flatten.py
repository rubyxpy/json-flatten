#!/usr/bin/env python3
"""JSON flatten/unflatten utility."""

import json
import sys
from typing import Any, Dict


def flatten_json(data: Dict[str, Any], parent_key: str = '', separator: str = '.') -> Dict[str, Any]:
    """Flatten nested JSON structure."""
    items = []
    for key, value in data.items():
        new_key = f"{parent_key}{separator}{key}" if parent_key else key
        if isinstance(value, dict):
            items.extend(flatten_json(value, new_key, separator).items())
        elif isinstance(value, list):
            for idx, item in enumerate(value):
                list_key = f"{new_key}[{idx}]"
                if isinstance(item, dict):
                    items.extend(flatten_json(item, list_key, separator).items())
                else:
                    items.append((list_key, item))
        else:
            items.append((new_key, value))
    return dict(items)


def unflatten_json(data: Dict[str, Any], separator: str = '.') -> Dict[str, Any]:
    """Unflatten JSON structure back to nested form."""
    result = {}
    for key, value in data.items():
        parts = key.split(separator)
        current = result
        for i, part in enumerate(parts[:-1]):
            if '[' in part:
                base, idx = part.rstrip(']').split('[')
                idx = int(idx)
                if base not in current:
                    current[base] = []
                while len(current[base]) <= idx:
                    current[base].append({})
                current = current[base][idx]
            else:
                if part not in current:
                    current[part] = {}
                current = current[part]
        
        last_key = parts[-1]
        if '[' in last_key:
            base, idx = last_key.rstrip(']').split('[')
            idx = int(idx)
            if base not in current:
                current[base] = []
            while len(current[base]) <= idx:
                current[base].append(None)
            current[base][idx] = value
        else:
            current[last_key] = value
    return result


def main():
    """CLI entry point."""
    if len(sys.argv) < 2:
        print("Usage: python flatten.py [flatten|unflatten] [--sep SEPARATOR]")
        print("Reads JSON from stdin, outputs to stdout")
        sys.exit(1)
    
    command = sys.argv[1]
    separator = '.'
    
    if '--sep' in sys.argv:
        sep_idx = sys.argv.index('--sep')
        if sep_idx + 1 < len(sys.argv):
            separator = sys.argv[sep_idx + 1]
    
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}", file=sys.stderr)
        sys.exit(1)
    
    if command == 'flatten':
        result = flatten_json(data, separator=separator)
    elif command == 'unflatten':
        result = unflatten_json(data, separator=separator)
    else:
        print(f"Unknown command: {command}", file=sys.stderr)
        sys.exit(1)
    
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()