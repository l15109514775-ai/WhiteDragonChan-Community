# Mesh and motion utilities

MIT · WhiteDragon · Python 3.10+ · standard library only

Run `python -B lib/test_motion.py -v` from the repository root. Tests use synthetic data.

| Entry point in `lib.motion` | Result |
| --- | --- |
| `read_pc2(buffer)` | Parse one little-endian POINTCACHE2 v1 buffer. Read with `cache.frame(i)` or iterate. Header and length are checked immediately. Finite XYZ values are checked on access. |
| `encode_pc2(frames, start=0, interval=1)` | Write fixed-topology samples to bytes. Preserve vertex order. Coordinates and clock use float32. |
| `peak_step(cache)` | Maximum per-vertex Euclidean displacement between consecutive samples, destination index and vertex index. Zero-based. Returns the first tie, or `None` for a single sample. |
| `edge_audit(faces, vertex_count)` | Polygon boundary, over-shared and inconsistent winding edge counts plus unused vertices. No welding, intersection test or print certification. |

Sample time is `start + i * interval` in the caller's time units. Distance uses the input length unit. The reader holds a view of the input buffer and decodes one requested sample at a time.

## Origin

Original project code extracted from the B72 point-cache packer, hair trajectory readback and printable-shell screen. The reusable version replaces scene-specific paths, geometry and array-library calls with a buffer API and ordinary Python iterables. No source model, artwork, dependencies or third-party code are bundled here.
