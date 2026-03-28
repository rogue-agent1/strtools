# strtools

String transformation and text processing toolkit. Case conversion, word count, wrap, slug, and more.

## Usage

```bash
# Case conversion (10 modes)
python3 strtools.py case "hello world" --to upper
python3 strtools.py case "HelloWorld" --to snake    # hello_world
python3 strtools.py case "hello_world" --to camel   # helloWorld
python3 strtools.py case "hello_world" --to pascal  # HelloWorld
python3 strtools.py case "HelloWorld" --to kebab    # hello-world

# Word/char count with frequency
python3 strtools.py count "hello world hello" --freq

# URL slug
python3 strtools.py slug "Hello World! 2026"  # hello-world-2026

# Truncate, reverse, repeat, pad, wrap
python3 strtools.py truncate "long text here" --max 10
python3 strtools.py reverse "hello"
python3 strtools.py repeat "ha" --times 3

# Line processing
python3 strtools.py lines file.txt --sort --unique --nonempty --number
```

## Zero dependencies. Single file. Python 3.8+.
