import argparse
from pathlib import Path

DEFAULT_EXTENSIONS = (".png", ".jpg", ".jpeg", ".jpe", ".jfif", ".webp", ".svg")


def collect_files(inputs, exts):
    """Expand directories and drop duplicates, keeping the order given."""
    files = []
    for item in inputs:
        path = Path(item).expanduser()

        if not path.exists():
            print(f"Error: '{item}' does not exist.")
        elif path.is_dir():
            # only the top level of the folder, no recursion
            matches = sorted(
                (f for f in path.iterdir() if f.is_file() and f.suffix.lower() in exts),
                key=lambda f: f.name,
            )
            if not matches:
                print(f"Warning: no image files found in directory '{item}'.")
            files += matches
        else:
            # files named directly are taken whatever their extension is
            files.append(path)

    # same file can turn up twice (e.g. a folder plus a file inside it)
    unique = {}
    for f in files:
        unique.setdefault(str(f.resolve()), f)
    return list(unique.values())


def make_var_name(path, taken):
    """my-icon.png -> my_icon_png, with _2, _3... added on clashes."""
    base = f"{path.stem}_{path.suffix[1:]}"
    base = "".join(c if c.isalnum() else "_" for c in base)

    name = base
    n = 2
    while name in taken:
        name = f"{base}_{n}"
        n += 1
    return name


def images_to_header(inputs, output_file, extensions=DEFAULT_EXTENSIONS):
    # accept both "png" and ".png"
    exts = {e.lower() if e.startswith(".") else "." + e.lower() for e in extensions}

    files = collect_files(inputs, exts)
    if not files:
        print("No image files to process.")
        return

    out = [f"""\
// ==========================================
// Auto-generated C++ header file for image assets
// Supported types: {", ".join(sorted(exts))}
// ==========================================

#pragma once
#include <cstddef>
#include <string>

namespace Assets {{

"""]

    taken = set()
    lookup = {}  # file name -> variable name, for get_asset()

    for path in files:
        var = make_var_name(path, taken)
        taken.add(var)
        data = path.read_bytes()

        out.append(f"    // Source: {path}\n")
        out.append(f"    inline constexpr unsigned char {var}[] = {{\n")
        for i in range(0, len(data), 12):  # 12 bytes per row
            row = ", ".join(f"0x{b:02X}" for b in data[i:i + 12])
            out.append(f"        {row},\n")
        out.append("    };\n")
        out.append(f"    inline constexpr size_t {var}_len = {len(data)};\n\n")

        if path.name in lookup:
            print(f"Warning: duplicate filename '{path.name}', "
                  "get_asset() will only return the first one.")
        else:
            lookup[path.name] = var

    out.append("    inline const unsigned char* get_asset(const std::string& name, size_t& size) {\n")
    for filename, var in lookup.items():
        out.append(
            f'        if (name == "{filename}") {{\n'
            f"            size = {var}_len;\n"
            f"            return {var};\n"
            "        }\n"
        )
    out.append(
        "        size = 0;\n"
        "        return nullptr;\n"
        "    }\n\n"
        "} // namespace Assets\n\n"
    )

    with open(output_file, "w", encoding="utf-8") as f:
        f.writelines(out)

    print(f"Successfully generated '{output_file}' with {len(lookup)} images!")


def main():
    default_ext = ",".join(e.lstrip(".") for e in DEFAULT_EXTENSIONS)

    parser = argparse.ArgumentParser(
        description="Convert image files (or a directory of them) into a C++ header."
    )
    parser.add_argument("inputs", nargs="+",
                        help="Image files and/or directories to include.")
    parser.add_argument("-o", "--output", default="images.h",
                        help="Output header file (default: images.h)")
    parser.add_argument("--ext", default=default_ext,
                        help="Comma-separated extensions to pick up when scanning "
                             f"directories (default: {default_ext})")
    args = parser.parse_args()

    extensions = [e.strip() for e in args.ext.split(",") if e.strip()]
    images_to_header(args.inputs, args.output, extensions)


if __name__ == "__main__":
    main()