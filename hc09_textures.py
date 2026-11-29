"""
Textures of the game files that the editor shows (the player and coach portraits).

The PS3 game stores each portrait as an ordinary DDS file (256x256, DXT3). The Xbox 360 game stores the same pictures as XPR2 files: the same DXT data, but with every pair of bytes swapped
and the blocks laid out in the console's tiled order. xpr2_to_dds() turns one into a DDS file an image library can read (checked against the PS3 pictures of the same players, which are the same
faces up to compression noise). Standard library only (no Tk, no Pillow).
"""
import struct

# GPU texture formats (the low 6 bits of the fetch constant's second word): format -> (bytes per 4x4 block, DDS four-character code)
_FORMATS = {18: (8, b"DXT1"), 19: (16, b"DXT3"), 20: (16, b"DXT5")}
_FETCH_IN_D3DTEXTURE = 28          # the fetch constant starts this far into the texture header of the TX2D resource


def _tiled_index(x, y, width_blocks, block_bytes):
    """Where the block at column x, row y of the picture is stored in an Xbox 360 tiled texture (in blocks). The standard tiled address of the console's GPU."""
    aligned = (width_blocks + 31) & ~31
    log_bpp = (block_bytes >> 2) + ((block_bytes >> 1) >> (block_bytes >> 2))
    macro = ((x >> 5) + (y >> 5) * (aligned >> 5)) << (log_bpp + 7)
    micro = ((x & 7) + ((y & 6) << 2)) << log_bpp
    offset = macro + ((micro & ~15) << 1) + (micro & 15) + ((y & 8) << (3 + log_bpp)) + ((y & 1) << 4)
    return (((offset & ~511) << 3) + ((offset & 448) << 2) + (offset & 63) + ((y & 16) << 7) + (((((y & 8) >> 2) + (x >> 3)) & 3) << 6)) >> log_bpp


def _dds_header(width, height, size, fourcc):
    header = bytearray(128)
    header[0:4] = b"DDS "
    struct.pack_into("<7I", header, 4, 124, 0x00081007, height, width, size, 0, 0)          # size, flags (caps, height, width, pixel format, linear size), height, width, linear size
    struct.pack_into("<2I4s", header, 76, 32, 4, fourcc)                                     # pixel format: size, FOURCC flag, code
    struct.pack_into("<I", header, 108, 0x1000)                                              # caps: texture
    return bytes(header)


def xpr2_to_dds(raw):
    """The DDS file (bytes) of an XPR2 file that holds one 2D DXT1, DXT3 or DXT5 texture. Raises ValueError for anything else."""
    if len(raw) < 12 + 16 or raw[:4] != b"XPR2":
        raise ValueError("not an XPR2 texture")
    header_size, data_size, count = struct.unpack(">III", raw[4:16])
    if count != 1:
        raise ValueError(f"an XPR2 file with {count} resources; only a single texture is read")
    kind, offset, _size, _name = struct.unpack(">4sIII", raw[16:32])
    fetch = 12 + offset + _FETCH_IN_D3DTEXTURE
    if kind != b"TX2D" or fetch + 12 > len(raw):
        raise ValueError("not a 2D texture")
    first, second, third = struct.unpack(">III", raw[fetch:fetch + 12])
    fmt, endian, tiled = second & 0x3F, (second >> 6) & 3, first >> 31
    width, height = (third & 0x1FFF) + 1, ((third >> 13) & 0x1FFF) + 1
    if fmt not in _FORMATS or width % 4 or height % 4:
        raise ValueError(f"texture format {fmt} at {width}x{height} is not supported")
    block, fourcc = _FORMATS[fmt]
    wide, high = width // 4, height // 4
    size = wide * high * block
    data = bytearray(raw[12 + header_size:12 + header_size + data_size])
    if len(data) < size:
        raise ValueError("the texture data is shorter than the picture needs")
    if endian == 1:                                    # every pair of bytes swapped
        data[0::2], data[1::2] = data[1::2], data[0::2]
    elif endian != 0:
        raise ValueError(f"byte order {endian} is not supported")
    if tiled:
        out = bytearray(size)
        for y in range(high):
            for x in range(wide):
                src = _tiled_index(x, y, wide, block) * block
                if src + block > len(data):
                    raise ValueError("the texture data does not fit its tiled layout")
                dst = (y * wide + x) * block
                out[dst:dst + block] = data[src:src + block]
    else:
        out = data[:size]
    return _dds_header(width, height, size, fourcc) + bytes(out)


def portrait_dds(raw):
    """A portrait as a DDS file: the PS3 one as it is, the Xbox 360 one converted. Raises ValueError for another kind of file."""
    if raw[:4] == b"DDS ":
        return raw
    if raw[:4] == b"XPR2":
        return xpr2_to_dds(raw)
    raise ValueError("the portrait is neither a DDS nor an XPR2 texture (another version of the game files?)")
