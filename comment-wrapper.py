#!/usr/bin/env python3
"""
Comment Wrapper - Wraps text file lines in print/echo comments
Preserves original text while making it syntactically valid as comments
"""

import sys
import argparse
from pathlib import Path


def wrap_lines(input_file, output_file, comment_style='python', preserve_empty=True):
    """
    Wrap each line of input file with comment syntax
    
    Args:
        input_file: Path to input file
        output_file: Path to output file
        comment_style: 'python' for print "", 'bash' for echo "", 'hash' for #
        preserve_empty: Keep empty lines as-is
    """
    
    # Define comment wrappers
    wrappers = {
        'python': lambda line: f'print "{line}"',
        'bash': lambda line: f'echo "{line}"',
        'hash': lambda line: f'# {line}',
        'slashes': lambda line: f'// {line}',
        'html': lambda line: f'<script>document.write("{line}<br>");</script>',
    }
    
    if comment_style not in wrappers:
        raise ValueError(f"Unknown comment style: {comment_style}. Choose from: {', '.join(wrappers.keys())}")
    
    wrapper_func = wrappers[comment_style]
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f_in:
            lines = f_in.readlines()
        
        wrapped_lines = []
        for line in lines:
            # Remove trailing newline for processing
            line_content = line.rstrip('\n\r')
            
            # Handle empty lines
            if not line_content.strip():
                if preserve_empty:
                    wrapped_lines.append('\n')
                else:
                    wrapped_lines.append(wrapper_func('') + '\n')
            else:
                # Escape quotes in the content for python/bash/html styles
                if comment_style in ['python', 'bash', 'html']:
                    # Escape double quotes
                    line_content = line_content.replace('"', '\\"')
                    # For HTML/JS, also escape other special characters
                    if comment_style == 'html':
                        line_content = line_content.replace('\\', '\\\\')
                        line_content = line_content.replace('\n', '\\n')
                        line_content = line_content.replace('\r', '\\r')
                
                wrapped_lines.append(wrapper_func(line_content) + '\n')
        
        # Write to output file
        with open(output_file, 'w', encoding='utf-8') as f_out:
            f_out.writelines(wrapped_lines)
        
        print(f"✓ Successfully wrapped {len(lines)} lines")
        print(f"  Input:  {input_file}")
        print(f"  Output: {output_file}")
        print(f"  Style:  {comment_style}")
        
    except FileNotFoundError:
        print(f"✗ Error: File not found: {input_file}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Wrap text file lines in print/echo comments while preserving content',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Python print style
  %(prog)s input.txt output.py
  
  # Bash echo style
  %(prog)s input.txt output.sh --style bash
  
  # Hash comments
  %(prog)s input.txt output.txt --style hash
  
  # Overwrite original file
  %(prog)s file.txt file.txt --style python

Available styles:
  python   - print "line content"
  bash     - echo "line content"
  hash     - # line content
  slashes  - // line content
  html     - <script>document.write("line content<br>");</script>
        '''
    )
    
    parser.add_argument('input_file', help='Input text file')
    parser.add_argument('output_file', help='Output file (can be same as input)')
    parser.add_argument('-s', '--style', 
                        choices=['python', 'bash', 'hash', 'slashes', 'html'],
                        default='python',
                        help='Comment style (default: python)')
    parser.add_argument('-e', '--no-preserve-empty', 
                        action='store_false',
                        dest='preserve_empty',
                        help='Wrap empty lines instead of preserving them')
    
    args = parser.parse_args()
    
    # Validate input file exists
    if not Path(args.input_file).exists():
        print(f"✗ Error: Input file does not exist: {args.input_file}", file=sys.stderr)
        sys.exit(1)
    
    wrap_lines(args.input_file, args.output_file, args.style, args.preserve_empty)


if __name__ == '__main__':
    main()