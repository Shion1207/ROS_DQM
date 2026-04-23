#!/usr/bin/env python3

from __future__ import annotations

import math
import pathlib
import struct
from typing import Iterable


Vec3 = tuple[float, float, float]
Tri = tuple[Vec3, Vec3, Vec3]


def vec_sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normalize(v: Vec3) -> Vec3:
    mag = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    if mag == 0:
        return (0.0, 0.0, 0.0)
    return (v[0] / mag, v[1] / mag, v[2] / mag)


def rotate_y(v: Vec3, angle: float) -> Vec3:
    c = math.cos(angle)
    s = math.sin(angle)
    return (c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2])


def rotate_z(v: Vec3, angle: float) -> Vec3:
    c = math.cos(angle)
    s = math.sin(angle)
    return (c * v[0] - s * v[1], s * v[0] + c * v[1], v[2])


def rotate_x(v: Vec3, angle: float) -> Vec3:
    c = math.cos(angle)
    s = math.sin(angle)
    return (v[0], c * v[1] - s * v[2], s * v[1] + c * v[2])


def transform(
    triangles: Iterable[Tri],
    *,
    translation: Vec3 = (0.0, 0.0, 0.0),
    rx: float = 0.0,
    ry: float = 0.0,
    rz: float = 0.0,
) -> list[Tri]:
    out: list[Tri] = []
    for tri in triangles:
        verts: list[Vec3] = []
        for v in tri:
            vv = rotate_x(v, rx)
            vv = rotate_y(vv, ry)
            vv = rotate_z(vv, rz)
            verts.append((vv[0] + translation[0], vv[1] + translation[1], vv[2] + translation[2]))
        out.append((verts[0], verts[1], verts[2]))
    return out


def make_box(size: Vec3) -> list[Tri]:
    sx, sy, sz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
    p = [
        (-sx, -sy, -sz),
        (sx, -sy, -sz),
        (sx, sy, -sz),
        (-sx, sy, -sz),
        (-sx, -sy, sz),
        (sx, -sy, sz),
        (sx, sy, sz),
        (-sx, sy, sz),
    ]
    return [
        (p[0], p[1], p[2]), (p[0], p[2], p[3]),
        (p[4], p[6], p[5]), (p[4], p[7], p[6]),
        (p[0], p[4], p[5]), (p[0], p[5], p[1]),
        (p[1], p[5], p[6]), (p[1], p[6], p[2]),
        (p[2], p[6], p[7]), (p[2], p[7], p[3]),
        (p[3], p[7], p[4]), (p[3], p[4], p[0]),
    ]


def make_cylinder(radius: float, length: float, segments: int) -> list[Tri]:
    tris: list[Tri] = []
    y0 = -length / 2.0
    y1 = length / 2.0
    for i in range(segments):
        a0 = 2.0 * math.pi * i / segments
        a1 = 2.0 * math.pi * (i + 1) / segments
        p0 = (radius * math.cos(a0), y0, radius * math.sin(a0))
        p1 = (radius * math.cos(a1), y0, radius * math.sin(a1))
        p2 = (radius * math.cos(a1), y1, radius * math.sin(a1))
        p3 = (radius * math.cos(a0), y1, radius * math.sin(a0))
        tris.append((p0, p1, p2))
        tris.append((p0, p2, p3))
        c0 = (0.0, y0, 0.0)
        c1 = (0.0, y1, 0.0)
        tris.append((c0, p1, p0))
        tris.append((c1, p3, p2))
    return tris


def revolve_profile(profile: list[tuple[float, float]], segments: int) -> list[Tri]:
    tris: list[Tri] = []
    for i in range(segments):
        a0 = 2.0 * math.pi * i / segments
        a1 = 2.0 * math.pi * (i + 1) / segments
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        for j in range(len(profile) - 1):
            r0, y0 = profile[j]
            r1, y1 = profile[j + 1]
            p00 = (r0 * c0, y0, r0 * s0)
            p01 = (r0 * c1, y0, r0 * s1)
            p10 = (r1 * c0, y1, r1 * s0)
            p11 = (r1 * c1, y1, r1 * s1)
            if r0 == 0.0:
                tris.append((p00, p11, p10))
            elif r1 == 0.0:
                tris.append((p00, p01, p11))
            else:
                tris.append((p00, p01, p11))
                tris.append((p00, p11, p10))
    return tris


def write_binary_stl(path: pathlib.Path, triangles: Iterable[Tri]) -> None:
    tris = list(triangles)
    header = b"Generated mecanum wheel mesh".ljust(80, b" ")
    with path.open("wb") as out:
        out.write(header)
        out.write(struct.pack("<I", len(tris)))
        for tri in tris:
            normal = normalize(cross(vec_sub(tri[1], tri[0]), vec_sub(tri[2], tri[0])))
            out.write(struct.pack("<3f", *normal))
            for v in tri:
                out.write(struct.pack("<3f", *v))
            out.write(struct.pack("<H", 0))


def build_tire() -> list[Tri]:
    profile = [
        (0.0, -0.017),
        (0.046, -0.017),
        (0.052, -0.015),
        (0.056, -0.010),
        (0.058, 0.0),
        (0.056, 0.010),
        (0.052, 0.015),
        (0.046, 0.017),
        (0.0, 0.017),
    ]
    return revolve_profile(profile, 64)


def build_hub() -> list[Tri]:
    tris: list[Tri] = []
    tris.extend(make_cylinder(0.014, 0.052, 36))
    tris.extend(transform(make_cylinder(0.032, 0.010, 36), translation=(0.0, 0.020, 0.0)))
    tris.extend(transform(make_cylinder(0.032, 0.010, 36), translation=(0.0, -0.020, 0.0)))
    rim = transform(make_cylinder(0.050, 0.006, 48), translation=(0.0, 0.022, 0.0))
    rim += transform(make_cylinder(0.050, 0.006, 48), translation=(0.0, -0.022, 0.0))
    tris.extend(rim)
    spoke = transform(make_box((0.038, 0.008, 0.010)), translation=(0.025, 0.0, 0.0))
    for i in range(8):
        tris.extend(transform(spoke, ry=i * math.pi / 4.0))
    return tris


def build_roller() -> list[Tri]:
    profile = [
        (0.0, -0.020),
        (0.008, -0.020),
        (0.010, -0.012),
        (0.0115, 0.0),
        (0.010, 0.012),
        (0.008, 0.020),
        (0.0, 0.020),
    ]
    return revolve_profile(profile, 28)


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    mesh_dir = root / "meshes"
    write_binary_stl(mesh_dir / "mecanum_tire.stl", build_tire())
    write_binary_stl(mesh_dir / "mecanum_hub.stl", build_hub())
    write_binary_stl(mesh_dir / "mecanum_roller.stl", build_roller())
    print("generated mecanum meshes")


if __name__ == "__main__":
    main()
