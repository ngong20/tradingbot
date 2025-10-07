#!/usr/bin/env python3
"""
Quick script to fix common markdown linting issues.
"""
import os
import re
from pathlib import Path

def fix_markdown_file(file_path):
    """Fix common markdown issues in a file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix 1: Add blank lines around headings
    content = re.sub(r'^(\#{1,6} .+)$', r'\n\1\n', content, flags=re.MULTILINE)
    
    # Fix 2: Add blank lines around lists
    content = re.sub(r'^(\s*[-*+]\s)', r'\n\1', content, flags=re.MULTILINE)
    content = re.sub(r'^(\s*\d+\.\s)', r'\n\1', content, flags=re.MULTILINE)
    
    # Fix 3: Add blank lines around fenced code blocks
    content = re.sub(r'^(\s*```)', r'\n\1', content, flags=re.MULTILINE)
    content = re.sub(r'^(\s*```\w*)$', r'\1\n', content, flags=re.MULTILINE)
    
    # Fix 4: Remove trailing spaces
    content = re.sub(r' +$', '', content, flags=re.MULTILINE)
    
    # Fix 5: Fix multiple blank lines
    content = re.sub(r'\n{3,}', '\n\n', content)
    
    # Fix 6: Add language to fenced code blocks
    content = re.sub(r'^```$', '```text', content, flags=re.MULTILINE)
    
    # Fix 7: Remove trailing punctuation from headings
    content = re.sub(r'^(\#{1,6} .+)[!?]+$', r'\1', content, flags=re.MULTILINE)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

def main():
    """Fix all markdown files."""
    # Get all markdown files
    md_files = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.md'):
                md_files.append(os.path.join(root, file))
    
    print(f"Found {len(md_files)} markdown files")
    
    for file_path in md_files:
        print(f"Fixing {file_path}...")
        try:
            fix_markdown_file(file_path)
            print(f"[OK] Fixed {file_path}")
        except Exception as e:
            print(f"[ERROR] Error fixing {file_path}: {e}")

if __name__ == "__main__":
    main()
