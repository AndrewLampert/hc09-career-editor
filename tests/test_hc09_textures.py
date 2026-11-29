import struct
import unittest

import hc09_textures as tex


def xpr2(linear, width, height, fmt=19, block=16, endian=1, tiled=1, count=1, kind=b"TX2D"):
    """An XPR2 file holding the linear DXT data, laid out the way the Xbox 360 stores it (tiled, byte pairs swapped)."""
    wide, high = width // 4, height // 4
    data = bytearray(len(linear))
    if tiled:
        for y in range(high):
            for x in range(wide):
                at = tex._tiled_index(x, y, wide, block) * block
                data[at:at + block] = linear[(y * wide + x) * block:(y * wide + x) * block + block]
    else:
        data[:] = linear
    if endian == 1:
        data[0::2], data[1::2] = data[1::2], data[0::2]
    # as in the game's files: magic, header size 2048, data size, then the header (which starts with the resource count and the resource entries), then the data
    header = bytearray(2048)
    struct.pack_into(">I4sIII", header, 0, count, kind, 48, 52, 24)
    struct.pack_into(">III", header, 48 + 28, (tiled << 31) | 2, (endian << 6) | fmt, (width - 1) | ((height - 1) << 13))
    return struct.pack(">4sII", b"XPR2", 2048, len(data)) + bytes(header) + bytes(data)


def blocks(count, block):
    return b"".join((i * 7919 % (1 << 32)).to_bytes(4, "big") * (block // 4) for i in range(count))


class Xpr2Tests(unittest.TestCase):
    def test_a_tiled_dxt3_portrait_comes_back_block_for_block(self):
        linear = blocks(64 * 64, 16)
        dds = tex.xpr2_to_dds(xpr2(linear, 256, 256))
        self.assertEqual(dds[:4], b"DDS ")
        self.assertEqual(struct.unpack_from("<II", dds, 12), (256, 256))         # height, width
        self.assertEqual(dds[84:88], b"DXT3")
        self.assertEqual(dds[128:], linear)

    def test_the_tiled_layout_places_every_block_once(self):
        places = sorted(tex._tiled_index(x, y, 64, 16) for y in range(64) for x in range(64))
        self.assertEqual(places, list(range(64 * 64)))

    def test_dxt1_and_dxt5_and_an_untiled_texture(self):
        small = blocks(32 * 32, 8)
        self.assertEqual(tex.xpr2_to_dds(xpr2(small, 128, 128, fmt=18, block=8))[128:], small)
        five = blocks(8 * 8, 16)
        out = tex.xpr2_to_dds(xpr2(five, 32, 32, fmt=20, tiled=0, endian=0))
        self.assertEqual((out[84:88], out[128:]), (b"DXT5", five))

    def test_what_it_does_not_read_is_refused_with_a_reason(self):
        good = xpr2(blocks(4 * 4, 16), 16, 16, tiled=0)
        for bad, why in ((b"DDS " + good[4:], "not an XPR2"), (xpr2(blocks(16, 16), 16, 16, count=2), "resources"),
                         (xpr2(blocks(16, 16), 16, 16, kind=b"TXCM", tiled=0), "2D texture"), (xpr2(blocks(16, 16), 16, 16, fmt=6, tiled=0), "format 6"),
                         (good[:-64], "shorter")):
            with self.assertRaisesRegex(ValueError, why):
                tex.xpr2_to_dds(bad)

    def test_a_ps3_portrait_passes_through_and_another_file_is_refused(self):
        dds = b"DDS " + b"x" * 200
        self.assertEqual(tex.portrait_dds(dds), dds)
        with self.assertRaisesRegex(ValueError, "neither a DDS nor an XPR2"):
            tex.portrait_dds(b"BGFA1.05")


if __name__ == "__main__":
    unittest.main()
