#!/usr/bin/env python3
"""Copy the pre-rendered b848 entry image to the grader output directory.

Standard library only: gen.py renders entry.png at build time, and this
entry point simply copies it where the grader expects it.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, destination)
    print(destination)


if __name__ == "__main__":
    main()
