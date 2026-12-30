#!/usr/bin/env python3
"""Rebuild The Ashen Chevalier v18 from its two approved MP4 inputs.

This is a project-specific conform, not a general H.264 editor. Input hashes
pin every assumption about MP4 tracks, AVC parameter sets and slice syntax.
The base supplies the full audio track. Only the last 1,040 video samples
come from the ending. No media is downloaded, decoded or re-encoded.

Python 3.9+ on a 64-bit system. No third-party packages are required.
"""

import argparse
import hashlib
import mmap
import os
import struct
import sys
from bisect import bisect_right
from contextlib import contextmanager
from itertools import accumulate, groupby
from pathlib import Path

BASE_SHA = "1fd399b0b6337e8b856eea00f85d38b6c7281bd7cdfb3903a1383f85c0805cd7"
ENDING_SHA = "225f6381e8c8f129e88eb043ecb8ed673ce324019e808570d9c0528a0eea8e26"
OUTPUT_SHA = "2764b382d43cdbe551ec8240493ed3f9d6934a57c0e4211867ecc18ba70ddcf8"

CUT = 14_441                  # Zero-based first replacement frame
END_FRAMES = 1_040
FRAME_TICKS = 1_000           # 60,000 Hz media timescale, 60 fps
DECODE_LEAD = 2 * FRAME_TICKS
CHUNK = 1 << 20


def require(condition, message):
    if not condition:
        raise ValueError(message)


@contextmanager
def checked_file(path, expected):
    with path.open("rb") as fp, mmap.mmap(fp.fileno(), 0, access=mmap.ACCESS_READ) as data:
        digest = hashlib.sha256(data).hexdigest()
        require(digest == expected,
                f"SHA-256 mismatch for {path}\nExpected {expected}\nReceived {digest}")
        yield data


def uint(value):
    return struct.pack(">I", value)


def uints(values):
    return struct.pack(f">{len(values)}I", *values)


def numbers(data, offset=8):
    return struct.unpack_from(f">{(len(data)-offset)//4}I", data, offset)


def boxes(data, bounds):
    """Yield box type and payload bounds for standard 32-bit MP4 boxes."""
    pos, end = bounds
    while pos < end:
        size, kind = struct.unpack_from(">I4s", data, pos)
        require(8 <= size <= end - pos, "Invalid MP4 box size")
        yield kind, (pos + 8, pos + size)
        pos += size


def box(data, bounds, kind, index=0):
    return [span for key, span in boxes(data, bounds) if key == kind][index]


def movie(data):
    return box(data, (0, len(data)), b"moov")


def video_table(data):
    span = box(data, movie(data), b"trak", 0)
    for key in (b"mdia", b"minf", b"stbl"):
        span = box(data, span, key)
    return {key: data[a:b] for key, (a, b) in boxes(data, span)}


def video_samples(table):
    """Map video sample number to file position and size using stsc/stco/stsz."""
    sizes = numbers(table[b"stsz"], 12)
    offsets = numbers(table[b"stco"])
    chunks = numbers(table[b"stsc"])
    first, count = chunks[::3], chunks[1::3]
    result = []
    for index, pos in enumerate(offsets, 1):
        for _ in range(count[bisect_right(first, index) - 1]):
            size = sizes[len(result)]
            result.append((pos, size))
            pos += size
    require(len(result) == len(sizes), "Inconsistent MP4 sample tables")
    return result


class SliceBits:
    """Read the short header preceding a CABAC-coded slice."""

    def __init__(self, data):
        self.bits = "".join(f"{n:08b}" for n in data[:128])
        self.pos = 0

    def take(self, n):
        self.pos += n
        return int(self.bits[self.pos - n:self.pos], 2)

    def ue(self):
        zeros = self.bits.index("1", self.pos) - self.pos
        self.pos += zeros
        return self.take(1 + zeros) - 1

    def se(self):
        n = self.ue()
        return (n + 1) // 2 if n % 2 else -(n // 2)


def signed_golomb(value):
    bits = bin(1 + (2 * value - 1 if value > 0 else -2 * value))[2:]
    return "0" * (len(bits) - 1) + bits


def conform_slice(nal, frame):
    """Translate the ending's headers to the base SPS/PPS, keeping CABAC bytes."""
    idr = (nal[0] & 31) == 5
    require(idr == (frame == 0), "Unexpected IDR position")
    r = SliceBits(nal[1:])
    require(r.ue() == 0 and r.ue() == (7 if idr else 5) and r.ue() == 0,
            "Expected a single I/P slice with PPS 0")
    require(r.take(4) == frame % 16, "Unexpected frame_num")
    if idr:
        r.ue()  # idr_pic_id
    poc_at = r.pos
    if idr:
        r.take(2)  # IDR reference picture flags
    else:
        if r.take(1):
            require(r.ue() == 0, "Unexpected reference index")
        require(r.take(1) == 0, "Unexpected reference list modification")
        r.ue()  # luma_log2_weight_denom
        r.ue()  # chroma_log2_weight_denom
        if r.take(1):
            r.se()
            r.se()
        if r.take(1):
            for _ in range(4):
                r.se()
        require(r.take(1) == 0, "Unexpected adaptive reference marking")
        r.ue()  # cabac_init_idc

    qp_start = r.pos
    qp = r.se()
    qp_end = r.pos
    if r.ue() != 1:  # disable_deblocking_filter_idc
        r.se()
        r.se()

    # Base POC type 0 needs six bits. Its initial QP is 15 versus 13
    # in the ending, so subtract two from the delta to preserve slice QP.
    header = (r.bits[:poc_at] + f"{(2 * frame) % 64:06b}" +
              r.bits[poc_at:qp_start] + signed_golomb(qp - 2) +
              r.bits[qp_end:r.pos])
    header += "1" * (-len(header) % 8)
    coded = int(header, 2).to_bytes(len(header) // 8, "big")
    payload_at = 1 + (r.pos + 7) // 8
    require(b"\x00\x00\x03" not in nal[1:payload_at], "Escaped input header")
    escaped = bytearray()
    for n in coded:
        if escaped[-2:] == b"\x00\x00" and n < 4:
            escaped.append(3)
        escaped.append(n)
    payload = nal[payload_at:]
    require(not (escaped[-1] == 0 and payload[0] == 0 and payload[1] < 4)
            and not (escaped[-2:] == b"\x00\x00" and payload[0] < 4),
            "Unexpected emulation-prevention boundary")
    return nal[:1] + escaped + payload


def conform_packet(packet, frame):
    result = bytearray()
    pos = 0
    while pos < len(packet):
        size = struct.unpack_from(">I", packet, pos)[0]
        nal = packet[pos + 4:pos + size + 4]
        pos += size + 4
        kind = nal[0] & 31
        if kind in (7, 8):  # The base carries the parameter sets in avcC.
            continue
        if kind in (1, 5):
            nal = conform_slice(nal, frame)
        else:
            require(kind == 6, "Unexpected NAL type")
        result.extend(uint(len(nal)))
        result.extend(nal)
    return result


def composition_offsets(table):
    """Keep the original display order, then account for the base's DTS lead."""
    entries = numbers(table[b"ctts"])
    offsets = [offset for n, offset in zip(entries[::2], entries[1::2])
               for _ in range(n)]
    offsets = offsets[:CUT] + [DECODE_LEAD] * END_FRAMES
    runs = [(sum(1 for _ in group), value) for value, group in groupby(offsets)]
    return uint(0) + uint(len(runs)) + b"".join(uints(pair) for pair in runs)


def build(base, ending, output):
    original, preview = video_table(base), video_table(ending)
    samples = video_samples(original)
    tail = video_samples(preview)
    require(len(samples) == CUT + END_FRAMES and len(tail) == END_FRAMES,
            "Unexpected frame count")

    # stss uses one-based sample numbers.
    old_keys, new_keys = numbers(original[b"stss"]), numbers(preview[b"stss"])
    require(CUT + 1 in old_keys and new_keys[0] == 1, "Cut is not on a sync frame")
    keys = [i for i in old_keys if i <= CUT] + [CUT + i for i in new_keys]
    packets = []
    for number, (pos, size) in enumerate(tail, 1):
        if number in new_keys:
            key = number
        packets.append(conform_packet(ending[pos:pos + size], number - key))

    sizes = [size for _, size in samples[:CUT]] + list(map(len, packets))
    replacements = {
        b"stss": uint(0) + uint(len(keys)) + uints(keys),
        b"ctts": composition_offsets(original),
        b"stsz": uint(0) + uint(0) + uint(len(sizes)) + uints(sizes),
    }
    moov_change = sum(len(v) - len(original[k]) for k, v in replacements.items())
    old_ends = [pos + size for pos, size in samples[CUT:]]
    shifts = [0] + list(accumulate(len(packet) - size
                                  for packet, (_, size) in zip(packets, samples[CUT:])))

    def relocate(pos):
        return pos + moov_change + shifts[bisect_right(old_ends, pos)]

    def update_boxes(bounds, track=-1):
        updated = bytearray()
        for kind, span in boxes(base, bounds):
            data = base[slice(*span)]
            if kind == b"trak":
                track += 1
            if kind in (b"trak", b"mdia", b"minf", b"stbl"):
                data = update_boxes(span, track)
            elif kind == b"stco":
                # Audio bytes stay untouched but their file positions also move.
                data = data[:8] + uints([relocate(pos) for pos in numbers(data)])
            elif track == 0 and kind in replacements:
                data = replacements[kind]
            updated.extend(uint(8 + len(data)) + kind + data)
        return updated

    left, right = movie(base)
    metadata = update_boxes((left, right))
    require(len(metadata) == right - left + moov_change, "Incorrect moov size")
    start, end = box(base, (0, len(base)), b"mdat")
    output.write(base[:left - 8] + uint(len(metadata) + 8) + b"moov" + metadata)
    output.write(base[right:start - 8] + uint(8 + end - start + shifts[-1]) + b"mdat")
    here = start
    for (pos, size), packet in zip(samples[CUT:], packets):
        while here < pos:
            stop = min(here + CHUNK, pos)
            output.write(base[here:stop])
            here = stop
        require(output.tell() == relocate(pos), "Invalid sample position")
        output.write(packet)
        here = pos + size
    output.write(base[here:end])


def verify(path):
    with checked_file(path, OUTPUT_SHA):
        print(f"{OUTPUT_SHA}  {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path, metavar="MP4", help="Check an existing v18 master")
    parser.add_argument("--base", type=Path, help="Exact Rean17.mp4 master")
    parser.add_argument("--ending", type=Path, help="Exact Rean_Finale_Retimed_HD.mp4 preview")
    parser.add_argument("--output", type=Path, help="New MP4 path, must not exist")
    args = parser.parse_args()
    paths = (args.base, args.ending, args.output)
    if args.verify:
        if any(paths):
            parser.error("--verify must be used alone")
        verify(args.verify)
        return
    if not all(paths):
        parser.error("provide --base, --ending and --output, or --verify")
    if os.path.lexists(args.output):
        parser.error(f"refusing to overwrite {args.output}")
    with checked_file(args.base, BASE_SHA) as base, checked_file(args.ending, ENDING_SHA) as ending:
        # Exclusive creation also rejects a path created after the initial check.
        output = args.output.open("xb")
        try:
            with output:
                build(base, ending, output)
            verify(args.output)
        except BaseException:
            args.output.unlink(missing_ok=True)
            raise


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f"conform: {error}")
