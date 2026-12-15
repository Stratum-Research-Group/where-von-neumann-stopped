#!/usr/bin/env python3
"""Lossless byte-exact archiver & unpacker for the 100,000,000-draw k=6 onset dataset.

Compresses all 500 chunk files (`c000_onsets.txt` .. `c499_onsets.txt`, 5.45 GB raw ASCII)
into 10 grouped `.k6pack.xz` archives (~21 MB each, ~213 MB total — 25.5x compression, well
under GitHub's 100 MB per-file limit) and unpacks them back to byte-for-byte identical
`cNNN_onsets.txt` files verified against the recorded SHA-256 manifest.

Standard library only (Python 3 `lzma`, `hashlib`, `struct`). Zero external dependencies.

Usage:
    # Unpack all 500 chunks and verify every SHA-256 against chunks_000_499.sha256:
    python3 scripts/k6_archive.py unpack \\
        --archive-dir data/k6_100M_compressed \\
        --out-dir tests/langton-ant/k6-100m-sampler/repro/chunks

    # Verify already-unpacked chunks against chunks_000_499.sha256:
    python3 scripts/k6_archive.py verify \\
        --archive-dir data/k6_100M_compressed \\
        --chunks-dir tests/langton-ant/k6-100m-sampler/repro/chunks

    # Pack 500 raw chunks into 10 .k6pack.xz archives and round-trip verify every hash:
    python3 scripts/k6_archive.py pack \\
        --chunks-dir tests/langton-ant/k6-100m-sampler/repro/chunks \\
        --archive-dir data/k6_100M_compressed
"""
import argparse
import concurrent.futures
import hashlib
import lzma
import os
import struct
import sys

MAGIC = b"K6PKv1\x00\x00"
ROWS_PER_CHUNK = 200_000
CHUNKS_PER_PACK = 50
TOTAL_CHUNKS = 500

DISPS_ENC = {"2,-2": 0, "2,2": 1, "-2,2": 2, "-2,-2": 3}
DISPS_DEC = ("2,-2", "2,2", "-2,2", "-2,-2")


def encode_chunk(raw_bytes: bytes) -> bytes:
    """Encode one 200,000-line chunk into 6 byte-transposed columns (1,200,000 bytes).

    Falls back to a raw-line block (tag=1) if any line ever deviates from the canonical
    certified k=6 schema, guaranteeing 100% lossless round-trip for every possible chunk.
    """
    lines = raw_bytes.decode("ascii").splitlines()
    if len(lines) != ROWS_PER_CHUNK:
        return b"\x01" + struct.pack("<I", len(raw_bytes)) + raw_bytes

    c_o0 = bytearray(ROWS_PER_CHUNK)
    c_o1 = bytearray(ROWS_PER_CHUNK)
    c_o2 = bytearray(ROWS_PER_CHUNK)
    c_d0 = bytearray(ROWS_PER_CHUNK)
    c_d1 = bytearray(ROWS_PER_CHUNK)
    c_dp = bytearray(ROWS_PER_CHUNK)

    for idx, ln in enumerate(lines):
        parts = ln.split()
        if (len(parts) != 10 or parts[0] != "sample" or int(parts[1]) != idx
                or parts[2] != "onset" or parts[4] != "status"
                or parts[6] != "steps" or parts[8] != "disp"):
            return b"\x01" + struct.pack("<I", len(raw_bytes)) + raw_bytes
        o = int(parts[3])
        st = int(parts[5])
        steps = int(parts[7])
        dcode = DISPS_ENC.get(parts[9])
        diff = steps - o - 2184
        if st != 0 or not (0 <= o < (1 << 24)) or not (0 <= diff < (1 << 16)) or dcode is None:
            return b"\x01" + struct.pack("<I", len(raw_bytes)) + raw_bytes
        c_o0[idx] = o & 0xFF
        c_o1[idx] = (o >> 8) & 0xFF
        c_o2[idx] = (o >> 16) & 0xFF
        c_d0[idx] = diff & 0xFF
        c_d1[idx] = (diff >> 8) & 0xFF
        c_dp[idx] = dcode

    return b"\x00" + bytes(c_o0 + c_o1 + c_o2 + c_d0 + c_d1 + c_dp)


def decode_chunk(buf: memoryview, offset: int):
    """Decode one chunk from buf[offset:], returning (raw_bytes, next_offset)."""
    tag = buf[offset]
    offset += 1
    if tag == 1:
        (nbytes,) = struct.unpack_from("<I", buf, offset)
        offset += 4
        raw = bytes(buf[offset:offset + nbytes])
        return raw, offset + nbytes
    if tag != 0:
        raise ValueError(f"Unknown chunk encoding tag: {tag}")

    n = ROWS_PER_CHUNK
    c_o0 = buf[offset:offset + n]
    c_o1 = buf[offset + n:offset + 2 * n]
    c_o2 = buf[offset + 2 * n:offset + 3 * n]
    c_d0 = buf[offset + 3 * n:offset + 4 * n]
    c_d1 = buf[offset + 4 * n:offset + 5 * n]
    c_dp = buf[offset + 5 * n:offset + 6 * n]

    out = [
        f"sample {i} onset {c_o0[i] | (c_o1[i] << 8) | (c_o2[i] << 16)} status 0 "
        f"steps {(c_o0[i] | (c_o1[i] << 8) | (c_o2[i] << 16)) + 2184 + (c_d0[i] | (c_d1[i] << 8))} "
        f"disp {DISPS_DEC[c_dp[i]]}\n"
        for i in range(n)
    ]
    return "".join(out).encode("ascii"), offset + 6 * n


def _pack_one_group(args):
    group_idx, chunks_dir, archive_dir, expected_hashes = args
    c_start = group_idx * CHUNKS_PER_PACK
    c_end = c_start + CHUNKS_PER_PACK
    pack_name = f"k6_chunks_{c_start:03d}_{c_end - 1:03d}.k6pack.xz"
    pack_path = os.path.join(archive_dir, pack_name)

    blocks = [MAGIC, struct.pack("<II", c_start, CHUNKS_PER_PACK)]
    raw_total = 0
    for c in range(c_start, c_end):
        fn = f"c{c:03d}_onsets.txt"
        raw = open(os.path.join(chunks_dir, fn), "rb").read()
        raw_total += len(raw)
        h = hashlib.sha256(raw).hexdigest()
        if expected_hashes and expected_hashes.get(fn) != h:
            raise RuntimeError(f"Input hash mismatch on {fn}: {h} != {expected_hashes.get(fn)}")
        enc = encode_chunk(raw)
        blocks.append(enc)

    payload = b"".join(blocks)
    compressed = lzma.compress(payload, preset=6)
    with open(pack_path, "wb") as fh:
        fh.write(compressed)

    # Round-trip verify every single chunk from the compressed archive in memory!
    decomp = memoryview(lzma.decompress(compressed))
    assert bytes(decomp[:8]) == MAGIC
    s0, cnt = struct.unpack_from("<II", decomp, 8)
    assert (s0, cnt) == (c_start, CHUNKS_PER_PACK)
    off = 16
    for c in range(c_start, c_end):
        fn = f"c{c:03d}_onsets.txt"
        rebuilt, off = decode_chunk(decomp, off)
        rh = hashlib.sha256(rebuilt).hexdigest()
        if expected_hashes and expected_hashes.get(fn) != rh:
            raise RuntimeError(f"Round-trip hash mismatch on {fn}: {rh}")
    assert off == len(decomp)
    pack_sha = hashlib.sha256(compressed).hexdigest()
    return group_idx, pack_name, raw_total, len(compressed), pack_sha


def load_manifest(manifest_path):
    hashes = {}
    if os.path.exists(manifest_path):
        with open(manifest_path) as fh:
            for ln in fh:
                parts = ln.strip().split()
                if len(parts) >= 2:
                    hashes[os.path.basename(parts[1])] = parts[0]
    return hashes


def cmd_pack(args):
    os.makedirs(args.archive_dir, exist_ok=True)
    manifest_src = args.manifest or os.path.join(os.path.dirname(args.chunks_dir.rstrip("/")),
                                                 "chunks_000_499.sha256")
    expected = load_manifest(manifest_src)
    if len(expected) != TOTAL_CHUNKS:
        raise SystemExit(f"Expected {TOTAL_CHUNKS} hashes in {manifest_src}, got {len(expected)}")

    manifest_dst = os.path.join(args.archive_dir, "chunks_000_499.sha256")
    with open(manifest_dst, "w") as fh:
        for c in range(TOTAL_CHUNKS):
            fn = f"c{c:03d}_onsets.txt"
            fh.write(f"{expected[fn]}  {fn}\n")

    tasks = [(g, args.chunks_dir, args.archive_dir, expected)
             for g in range(TOTAL_CHUNKS // CHUNKS_PER_PACK)]
    workers = min(len(tasks), os.cpu_count() or 4)
    print(f"Packing {TOTAL_CHUNKS} chunks into {len(tasks)} .k6pack.xz archives using {workers} workers...")
    results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for res in ex.map(_pack_one_group, tasks):
            g, pname, raw_b, cmp_b, psha = res
            print(f"  [{g + 1:2d}/10] {pname}: {raw_b / 1e6:6.1f} MB -> {cmp_b / 1e6:5.2f} MB "
                  f"({raw_b / cmp_b:4.1f}x)  sha256={psha[:16]}...  [50/50 round-trip OK]")
            results.append(res)

    packs_sha_path = os.path.join(args.archive_dir, "packs.sha256")
    with open(packs_sha_path, "w") as fh:
        for _, pname, _, _, psha in sorted(results):
            fh.write(f"{psha}  {pname}\n")

    tot_raw = sum(r[2] for r in results)
    tot_cmp = sum(r[3] for r in results)
    print(f"\nDone: {tot_raw:,} B ({tot_raw / 1e9:.2f} GB) -> {tot_cmp:,} B ({tot_cmp / 1e6:.1f} MB), "
          f"{tot_raw / tot_cmp:.1f}x lossless compression; 500/500 chunks verified byte-for-byte.")


def _unpack_one_group(args):
    pack_path, out_dir, expected = args
    compressed = open(pack_path, "rb").read()
    decomp = memoryview(lzma.decompress(compressed))
    if bytes(decomp[:8]) != MAGIC:
        raise RuntimeError(f"Bad magic header in {pack_path}")
    c_start, cnt = struct.unpack_from("<II", decomp, 8)
    off = 16
    for c in range(c_start, c_start + cnt):
        fn = f"c{c:03d}_onsets.txt"
        raw, off = decode_chunk(decomp, off)
        h = hashlib.sha256(raw).hexdigest()
        if expected and expected.get(fn) != h:
            raise RuntimeError(f"SHA-256 mismatch unpacking {fn}: {h} != {expected.get(fn)}")
        with open(os.path.join(out_dir, fn), "wb") as fh:
            fh.write(raw)
    return os.path.basename(pack_path), c_start, cnt


def cmd_unpack(args):
    os.makedirs(args.out_dir, exist_ok=True)
    expected = load_manifest(os.path.join(args.archive_dir, "chunks_000_499.sha256"))
    packs = sorted(
        os.path.join(args.archive_dir, f)
        for f in os.listdir(args.archive_dir)
        if f.endswith(".k6pack.xz")
    )
    if not packs:
        raise SystemExit(f"No .k6pack.xz archives found in {args.archive_dir}")
    workers = min(len(packs), os.cpu_count() or 4)
    total_unpacked = 0
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for pname, c_start, cnt in ex.map(_unpack_one_group, [(p, args.out_dir, expected) for p in packs]):
            total_unpacked += cnt
            print(f"  unpacked & verified {pname} -> c{c_start:03d}..c{c_start + cnt - 1:03d} ({cnt} chunks OK)")
    print(f"All {total_unpacked} chunks unpacked to {args.out_dir} and SHA-256 verified.")


def cmd_verify(args):
    expected = load_manifest(os.path.join(args.archive_dir, "chunks_000_499.sha256"))
    ok = 0
    for fn, exp_h in sorted(expected.items()):
        p = os.path.join(args.chunks_dir, fn)
        if not os.path.exists(p):
            raise SystemExit(f"MISSING: {p}")
        got = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if got != exp_h:
            raise SystemExit(f"MISMATCH on {fn}: {got} != {exp_h}")
        ok += 1
    print(f"Verified {ok}/{len(expected)} raw chunk files byte-for-byte against chunks_000_499.sha256.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_pack = sub.add_parser("pack", help="compress 500 raw chunks into 10 .k6pack.xz archives")
    p_pack.add_argument("--chunks-dir", required=True)
    p_pack.add_argument("--archive-dir", required=True)
    p_pack.add_argument("--manifest", default=None)

    p_unpack = sub.add_parser("unpack", help="unpack .k6pack.xz archives into byte-identical chunk files")
    p_unpack.add_argument("--archive-dir", required=True)
    p_unpack.add_argument("--out-dir", required=True)

    p_ver = sub.add_parser("verify", help="verify unpacked chunk files against chunks_000_499.sha256")
    p_ver.add_argument("--archive-dir", required=True)
    p_ver.add_argument("--chunks-dir", required=True)

    args = ap.parse_args()
    if args.cmd == "pack":
        cmd_pack(args)
    elif args.cmd == "unpack":
        cmd_unpack(args)
    else:
        cmd_verify(args)


if __name__ == "__main__":
    main()
