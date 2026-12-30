# SPDX-License-Identifier: MIT
"""Self-contained tests, using only synthetic coordinates."""
import struct
import unittest

from motion import edge_audit, encode_pc2, peak_step, read_pc2


class MotionTests(unittest.TestCase):
    def test_layout_and_roundtrip(self):
        sample = struct.pack("<12siiffi6f", b"POINTCACHE2\0", 1, 1, -2, 0.5, 2,
                             1, 2, 3, 4, 6, 3)
        cache = read_pc2(sample)
        self.assertEqual((cache.vertices, cache.samples), (1, 2))
        self.assertEqual(cache.frame(1), ((4, 6, 3),))
        self.assertEqual(peak_step(cache), (5, 1, 0))
        self.assertEqual(encode_pc2(cache, start=cache.start, interval=cache.interval), sample)
        with self.assertRaises(IndexError):
            cache.frame(-1)

    def test_stationary_and_tied(self):
        f = [(0, 1, 2), (0, 2, 1)]
        self.assertIsNone(peak_step(read_pc2(encode_pc2([f]))))
        self.assertEqual(peak_step(read_pc2(encode_pc2([f, f, f]))), (0, 1, 0))

    def test_bad_data(self):
        sample = encode_pc2([[(0, 0, 0)]])
        for raw in (b"", b"!" + sample[1:], sample[:-1], sample + b"x"):
            with self.assertRaises(ValueError):
                read_pc2(raw)
        for frames in ([], [[]], [[(0, 1, 2)], []], [[(0, float("nan"), 0)]]):
            with self.assertRaises(ValueError):
                encode_pc2(frames)
        with self.assertRaises(ValueError):
            read_pc2(sample[:-4] + struct.pack("<f", float("inf"))).frame(0)
        for interval in (0, -1, 1e-60, float("nan")):
            with self.assertRaises(ValueError):
                encode_pc2([[(1, 0, 0)]], interval=interval)

    def test_topology(self):
        faces = [(0, 1, 2), (0, 2, 3), (3, 2, 1), (0, 3, 1)]
        self.assertEqual(edge_audit(faces, 5),
                         dict(edges=6, boundary=0, shared_gt2=0,
                              winding_conflict=0, unused_by_faces=1))
        self.assertEqual(edge_audit(faces[:-1], 4)["boundary"], 3)
        self.assertEqual(edge_audit(faces + [(0, 1, 4)], 5)["shared_gt2"], 1)
        self.assertEqual(edge_audit([(0, 1, 2), (0, 1, 3)], 4)["winding_conflict"], 1)
        for f in [(0, 0, 1), (0, 2), (0, 1, 5), (-1, 3, 1)]:
            with self.assertRaises(ValueError):
                edge_audit([f], 4)


if __name__ == "__main__":
    unittest.main()

