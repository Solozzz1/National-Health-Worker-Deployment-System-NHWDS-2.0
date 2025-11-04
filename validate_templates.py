#!/usr/bin/env python
"""
Template Validation Script for NHWDS
Checks all Django templates for syntax errors and potential issues.
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nhwds_project.settings')
django.setup()

from django.template import Template, TemplateSyntaxError
from django.template.loader import get_template
from pathlib import Path

def validate_template(template_path):
    """
    Validate a single template file.
    Returns (is_valid, error_message)
    """
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Try to compile the template
        Template(content)
        return True, None
    except TemplateSyntaxError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"

def main():
    """
    Main validation function.
    """
    print("=" * 70)
    print("NHWDS Template Validation")
    print("=" * 70)
    print()

    # Find all template files
    templates_dir = Path('nhwds/templates')
    template_files = list(templates_dir.rglob('*.html'))

    print(f"Found {len(template_files)} template files to validate")
    print()

    errors = []
    valid_count = 0

    for template_file in template_files:
        relative_path = template_file.relative_to(templates_dir.parent)
        is_valid, error_msg = validate_template(template_file)

        if is_valid:
            valid_count += 1
            print(f"✓ {relative_path}")
        else:
            errors.append((relative_path, error_msg))
            print(f"✗ {relative_path}")
            print(f"  Error: {error_msg}")

    print()
    print("=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Total templates: {len(template_files)}")
    print(f"Valid templates: {valid_count}")
    print(f"Templates with errors: {len(errors)}")
    print()

    if errors:
        print("Templates with errors:")
        for path, error in errors:
            print(f"  - {path}")
            print(f"    {error}")
        print()
        return 1
    else:
        print("All templates are valid!")
        return 0

if __name__ == '__main__':
    # Handle Unicode output on Windows
    if sys.platform == 'win32':
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

    sys.exit(main())
