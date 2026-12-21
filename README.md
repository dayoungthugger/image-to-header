A small Python script that embeds image files directly into a C++ header as constexpr byte arrays.

### Requirements

- Python 3.7+

### Usage

```bash
python import_sys.py [inputs...] [-o output.h] [--ext png,jpg,...]
```

**Arguments:**

| Argument | Description | Default |
|---|---|---|
| `inputs` | One or more image files and/or directories | *(required)* |
| `-o`, `--output` | Output header file | `images.h` |
| `--ext` | Comma-separated extensions to scan in directories | `png,jpg,jpeg,jpe,jfif,webp,svg` |

**Examples:**

```bash
# Single image → images.h
python import_sys.py logo.png

# Whole directory → assets.h
python import_sys.py ./icons -o assets.h

# Multiple inputs, custom extensions
python import_sys.py hero.png ./ui --ext png,webp -o sprites.h
```
