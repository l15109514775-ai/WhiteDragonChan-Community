# SPDX-License-Identifier: MIT
"""PC2 v1 interchange and motion checks. Python 3.10+, standard library only."""

from collections import Counter
from dataclasses import dataclass
from math import dist, isfinite
from operator import index
from struct import Struct

_SIGNATURE = b"POINTCACHE2\0"
_HEADER = Struct("<12siiffi")
_XYZ = Struct("<fff")


@dataclass(frozen=True)
class PointCache:
    """Samples stay in a buffer. Coordinates are validated when the frame is read."""

    vertices: int
    samples: int
    start: float
    interval: float
    _payload: memoryview

    def frame(self, number):
        """Return one tuple of XYZ tuples. The sample index is zero based."""
        number = index(number)
        if not 0 <= number < self.samples:
            raise IndexError(number)
        stride = _XYZ.size * self.vertices
        block = self._payload[number * stride:(number + 1) * stride]
        xyz = tuple(_XYZ.iter_unpack(block))
        if not all(isfinite(x) for point in xyz for x in point):
            raise ValueError("Non-finite coordinate")
        return xyz

    def __iter__(self):
        for number in range(self.samples):
            yield self.frame(number)


def read_pc2(buffer):
    """Read one complete binary point cache. Keep the buffer unchanged during use."""
    data = memoryview(buffer).cast("B")
    if len(data) < _HEADER.size:
        raise ValueError("Incomplete PC2 header")
    magic, version, points, start, interval, samples = _HEADER.unpack_from(data)
    if magic != _SIGNATURE or version != 1:
        raise ValueError("Unsupported point cache")
    if not (isfinite(start) and isfinite(interval) and interval > 0):
        raise ValueError("Invalid sample clock")
    payload = data[_HEADER.size:]
    if min(points, samples) < 1 or len(payload) != points * samples * _XYZ.size:
        raise ValueError("Invalid dimensions or byte length")
    return PointCache(points, samples, start, interval, payload)


def encode_pc2(frames, *, start=0.0, interval=1.0):
    """Return PC2 bytes from an iterable of frames with stable point order."""
    data = bytearray(_HEADER.size)
    width = count = 0
    for count, frame in enumerate(frames, 1):
        row = 0
        for row, point in enumerate(frame, 1):
            x, y, z = point
            if not all(map(isfinite, (x, y, z))):
                raise ValueError("Non-finite coordinate")
            data.extend(_XYZ.pack(x, y, z))
        if count == 1:
            width = row
        if row != width or not width:
            raise ValueError("Expected a fixed positive number of vertices")
    _HEADER.pack_into(data, 0, _SIGNATURE, 1, width, start, interval, count)
    # Validate the clock after conversion to IEEE float32, including underflow.
    read_pc2(data)
    return bytes(data)


def peak_step(cache):
    """Return peak distance, destination sample and vertex. A single sample returns None."""
    frames = iter(cache)
    prev = next(frames)
    best = None
    for sample, current in enumerate(frames, 1):
        for vertex, (a, b) in enumerate(zip(prev, current, strict=True)):
            value = dist(a, b)
            if best is None or value > best[0]:
                best = (value, sample, vertex)
        prev = current
    return best


def edge_audit(faces, vertex_count):
    """Count polygon edge incidences before any weld. Index order defines winding."""
    vertex_count = index(vertex_count)
    if vertex_count < 0:
        raise ValueError("Negative vertex count")
    degree = Counter()
    winding = Counter()
    used = set()
    for face in faces:
        ids = tuple(map(index, face))
        if len(set(ids)) != len(ids) or len(ids) < 3:
            raise ValueError("Faces must contain at least three distinct indices without repeats")
        if min(ids) < 0 or max(ids) >= vertex_count:
            raise ValueError("Vertex index out of range")
        used.update(ids)
        for a, b in zip(ids, ids[1:] + ids[:1]):
            edge = (min(a, b), max(a, b))
            degree[edge] += 1
            winding[edge] += 1 if a < b else -1
    return {
        "edges": len(degree),
        "boundary": sum(n == 1 for n in degree.values()),
        "shared_gt2": sum(n > 2 for n in degree.values()),
        "winding_conflict": sum(n == 2 and winding[e] != 0 for e, n in degree.items()),
        "unused_by_faces": vertex_count - len(used),
    }

