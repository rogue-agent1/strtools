#!/usr/bin/env python3
"""strtools — String transformation and text processing toolkit.

Usage:
    strtools.py case "hello world" --to upper
    strtools.py case "HelloWorld" --to snake
    strtools.py count "hello world hello"
    strtools.py wrap "long text..." --width 40
    strtools.py pad "hello" --width 20 --align center
    strtools.py repeat "ha" --times 3
    strtools.py reverse "hello"
    strtools.py truncate "long text here" --max 10
    strtools.py slug "Hello World! 2026"
    strtools.py lines file.txt --sort --unique
"""

import sys
import re
import json
import argparse
from collections import Counter


def to_snake(s):
    s = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', s)
    s = re.sub(r'([a-z\d])([A-Z])', r'\1_\2', s)
    return re.sub(r'[-\s]+', '_', s).lower()

def to_camel(s):
    parts = re.split(r'[-_\s]+', s)
    return parts[0].lower() + ''.join(w.capitalize() for w in parts[1:])

def to_pascal(s):
    return ''.join(w.capitalize() for w in re.split(r'[-_\s]+', s))

def to_kebab(s):
    return to_snake(s).replace('_', '-')

def to_title(s):
    small = {'a','an','the','and','but','or','for','nor','in','on','at','to','by','of','up','is'}
    words = s.split()
    result = []
    for i, w in enumerate(words):
        if i == 0 or w.lower() not in small:
            result.append(w.capitalize())
        else:
            result.append(w.lower())
    return ' '.join(result)

CASE_MAP = {
    'upper': str.upper,
    'lower': str.lower,
    'title': to_title,
    'snake': to_snake,
    'camel': to_camel,
    'pascal': to_pascal,
    'kebab': to_kebab,
    'constant': lambda s: to_snake(s).upper(),
    'swap': str.swapcase,
    'capitalize': str.capitalize,
}


def cmd_case(args):
    text = args.text if args.text != '-' else sys.stdin.read().strip()
    fn = CASE_MAP.get(args.to)
    if not fn:
        print(f'Unknown case: {args.to}. Options: {", ".join(CASE_MAP)}', file=sys.stderr)
        sys.exit(1)
    print(fn(text))


def cmd_count(args):
    text = args.text if args.text != '-' else sys.stdin.read()
    words = text.split()
    lines = text.count('\n') + (1 if text and not text.endswith('\n') else 0)
    chars = len(text)
    unique = len(set(w.lower() for w in words))
    
    print(f'Characters: {chars:,}')
    print(f'Words:      {len(words):,}')
    print(f'Lines:      {lines:,}')
    print(f'Unique:     {unique:,}')
    
    if args.freq:
        print(f'\nTop words:')
        for word, count in Counter(w.lower() for w in words).most_common(10):
            print(f'  {count:>4} {word}')


def cmd_wrap(args):
    text = args.text if args.text != '-' else sys.stdin.read().strip()
    import textwrap
    print(textwrap.fill(text, width=args.width))


def cmd_pad(args):
    text = args.text
    w = args.width
    if args.align == 'left':
        print(text.ljust(w, args.char))
    elif args.align == 'right':
        print(text.rjust(w, args.char))
    elif args.align == 'center':
        print(text.center(w, args.char))


def cmd_repeat(args):
    sep = args.sep
    print(sep.join([args.text] * args.times))


def cmd_reverse(args):
    text = args.text if args.text != '-' else sys.stdin.read().strip()
    if args.words:
        print(' '.join(text.split()[::-1]))
    else:
        print(text[::-1])


def cmd_truncate(args):
    text = args.text if args.text != '-' else sys.stdin.read().strip()
    if len(text) <= args.max:
        print(text)
    else:
        print(text[:args.max - len(args.suffix)] + args.suffix)


def cmd_slug(args):
    text = args.text.lower()
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    text = re.sub(r'[\s-]+', '-', text).strip('-')
    print(text)


def cmd_lines(args):
    if args.file == '-':
        lines = sys.stdin.readlines()
    else:
        with open(args.file) as f:
            lines = f.readlines()
    
    lines = [l.rstrip('\n') for l in lines]
    
    if args.strip:
        lines = [l.strip() for l in lines]
    if args.nonempty:
        lines = [l for l in lines if l]
    if args.unique:
        seen = set()
        unique = []
        for l in lines:
            if l not in seen:
                seen.add(l)
                unique.append(l)
        lines = unique
    if args.sort:
        lines.sort(key=str.lower if not args.case_sensitive else None)
    if args.reverse:
        lines.reverse()
    if args.number:
        for i, l in enumerate(lines, 1):
            print(f'{i:>4} {l}')
    else:
        for l in lines:
            print(l)


def main():
    p = argparse.ArgumentParser(description='String transformation toolkit')
    sub = p.add_subparsers(dest='cmd', required=True)

    s = sub.add_parser('case', help='Convert case')
    s.add_argument('text')
    s.add_argument('--to', required=True, choices=list(CASE_MAP.keys()))
    s.set_defaults(func=cmd_case)

    s = sub.add_parser('count', help='Count chars/words/lines')
    s.add_argument('text', nargs='?', default='-')
    s.add_argument('--freq', action='store_true')
    s.set_defaults(func=cmd_count)

    s = sub.add_parser('wrap', help='Word wrap text')
    s.add_argument('text', nargs='?', default='-')
    s.add_argument('--width', type=int, default=80)
    s.set_defaults(func=cmd_wrap)

    s = sub.add_parser('pad', help='Pad string to width')
    s.add_argument('text')
    s.add_argument('--width', type=int, default=20)
    s.add_argument('--align', choices=['left', 'right', 'center'], default='left')
    s.add_argument('--char', default=' ')
    s.set_defaults(func=cmd_pad)

    s = sub.add_parser('repeat', help='Repeat string')
    s.add_argument('text')
    s.add_argument('--times', type=int, default=3)
    s.add_argument('--sep', default='')
    s.set_defaults(func=cmd_repeat)

    s = sub.add_parser('reverse', help='Reverse string or words')
    s.add_argument('text', nargs='?', default='-')
    s.add_argument('--words', action='store_true')
    s.set_defaults(func=cmd_reverse)

    s = sub.add_parser('truncate', help='Truncate to max length')
    s.add_argument('text', nargs='?', default='-')
    s.add_argument('--max', type=int, default=50)
    s.add_argument('--suffix', default='...')
    s.set_defaults(func=cmd_truncate)

    s = sub.add_parser('slug', help='Generate URL slug')
    s.add_argument('text')
    s.set_defaults(func=cmd_slug)

    s = sub.add_parser('lines', help='Process lines from file')
    s.add_argument('file', nargs='?', default='-')
    s.add_argument('--sort', action='store_true')
    s.add_argument('--reverse', action='store_true')
    s.add_argument('--unique', action='store_true')
    s.add_argument('--strip', action='store_true')
    s.add_argument('--nonempty', action='store_true')
    s.add_argument('--number', action='store_true')
    s.add_argument('--case-sensitive', action='store_true')
    s.set_defaults(func=cmd_lines)

    args = p.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
