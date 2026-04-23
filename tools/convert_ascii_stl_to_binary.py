#!/usr/bin/env python3

from __future__ import annotations

import argparse
import pathlib
import struct


def parse_ascii_stl(path: pathlib.Path) -> list[tuple[tuple[float, float, float], list[tuple[float, float, float]]]]:
    facets = []
    current_normal = None
    current_vertices = []

    with path.open("r", encoding="utf-8") as infp:
        for raw_line in infp:
            line = raw_line.strip()
            if not line:
                continue

            parts = line.split()
            if parts[0] == "facet" and len(parts) >= 5 and parts[1] == "normal":
                current_normal = (float(parts[2]), float(parts[3]), float(parts[4]))
                current_vertices = []
            elif parts[0] == "vertex" and len(parts) >= 4:
                current_vertices.append((float(parts[1]), float(parts[2]), float(parts[3])))
            elif parts[0] == "endfacet":
                if current_normal is None or len(current_vertices) != 3:
                    raise ValueError(f"Invalid ASCII STL facet in {path}")
                facets.append((current_normal, current_vertices))
                current_normal = None
                current_vertices = []

    if not facets:
        raise ValueError(f"No facets found in {path}")

    return facets


def write_binary_stl(
    path: pathlib.Path,
    facets: list[tuple[tuple[float, float, float], list[tuple[float, float, float]]]],
) -> None:
    header = b"Converted from ASCII STL by robot_arm_bot".ljust(80, b" ")
    with path.open("wb") as outfp:
        outfp.write(header)
        outfp.write(struct.pack("<I", len(facets)))
        for normal, vertices in facets:
            outfp.write(struct.pack("<3f", *normal))
            for vertex in vertices:
                outfp.write(struct.pack("<3f", *vertex))
            outfp.write(struct.pack("<H", 0))


def convert_file(path: pathlib.Path) -> None:
    facets = parse_ascii_stl(path)
    write_binary_stl(path, facets)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", help="ASCII STL files to convert in place")
    args = parser.parse_args()

    for item in args.paths:
        path = pathlib.Path(item)
        convert_file(path)
        print(f"converted {path}")


if __name__ == "__main__":
    main()
