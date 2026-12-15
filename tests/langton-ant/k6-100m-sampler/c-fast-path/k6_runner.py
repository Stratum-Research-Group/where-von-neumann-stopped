#!/usr/bin/env python3
"""k6_runner.py -- chunk runner for the k = 6 two-colour onset sample.

Walks the chunk plan, runs the C sampler one chunk at a time, and verifies every
chunk before banking it. Standard library only.

    python3 k6_runner.py status
    python3 k6_runner.py run            # one pending chunk
    python3 k6_runner.py run 4          # four
    python3 k6_runner.py run 4 --dir ~/k6

The plan: 6 by 6 box, density 50 per cent, 100,000,000 draws as 500 chunks of
200,000. Chunk c covers draws [200000*c, 200000*(c+1)) and is written to
cNNN_onsets.txt only when the sampler exits cleanly.

Verification, and it is the point of this file: every chunk must have exactly
200,000 lines, every line must parse as "sample i onset s status st steps n disp
dx,dy" with i counting 0..199999 in order, and the chunk's SHA-256 must equal the
banked reference value for that chunk index where one exists. A chunk that fails
any of those stops the run and is not banked, so a bad chunk cannot pass silently.
The reference hashes are the ones the reference machine produced; because the
seeding is deterministic in the chunk index, a correct run on any machine
reproduces them byte for byte, which makes this a cross-machine check and not just
a corruption check.

Requires onset_s built next to it:
    gcc -O3 -march=native -o onset_s onset_s.c -lm
"""
import hashlib
import os
import subprocess
import sys
import time

SEED = 20261214
W = H = 6
DENSITY_PCT = 50
CHUNK = 200000
CHUNKS = 500
CAP = 5000000
REFERENCE_SHA256 = {
    0: "470df2500b02f1688a45ab90fd53eb678edf650e3f239ab999a51057a73b074d",
    1: "ac41efd1877744fb0ba9ef63cc995992ece058436d9cb067d1a3e1cfb5b95b42",
    2: "5d75b54adb24351d25e8c0c8b7495b441992d05b315fd4c35b5956fb78707cc2",
    3: "2fb0a8a15ac0645eae69d697b375381b2bdae78801b159c72105958f35cee69f",
    4: "d07c6208ccab5d45658d02d142da0c53abde893db0d249eac1d39e4ec55f8c05",
    5: "7ad5779fc20abb63adc8973c6870d939e25543f0a76bda785abd074db1a2cb53",
    6: "224fc094a5f61ac24aac7628ad0b1b6bdcd81ade61e777ff3ebdf512101be5d1",
    7: "82792617c1de4e6617667fc5de9bee6638f5bcc1a2e0c8cef5a65c0bc2b254a3",
    8: "84938aa884440f0846464da5bd7d6e21d3b739783599423063d662595c16ed82",
    9: "9926f30b147b0a3a98a2973f108336723c917ceb919537cd95b80dd2019ced27",
    10: "918068672d43962544a8acd6aea77380a5533aa2378cb5bc5bddab525c5a4500",
    11: "91672541b0ac399f5f194caa09cfb052dc009be078a3ca0ae5059084b77f6901",
    12: "0e97e31a8632052cc034b78d67bf70c173e19b335d5b4ab14444689b125c3c73",
    13: "946725fbf4b64a1a8b41ac5bacacda665f9905e909ae566948d679cae4edab58",
    14: "46cfecb84c4328b514b60be5dcc21ff5c9b013e107795cefef7547aa1ab9404b",
    15: "3a5754906b0e512f34f7a95c2c336a0c8f708b476718b78a727eb25e65219b5f",
    16: "c6bf9d8bdf0ad613869109737006922f326431de4e04e6a888f53028dd49be01",
    17: "be741d5f9aec0f1b41dc3134698b03aad655561752a731fadfc57ac897ded9c3",
    18: "cc66e9e2ab1ab8fe8b007cfce0740ee87c94393056b875ae0e9ff4c9471fe2b5",
    19: "3fd9a0d3d021b212d045d7b212e605d47b8c0c48d9580681b7cd05c57ba52863",
    20: "afb68df1a0b7a68c31597b42e69335c14436ce1a90e07d1f4faf179c47eda158",
    21: "4f44bbcda711871d79bec6a6dfd9bd3b9646357b2b5e4d958ce221650744dfdb",
    22: "eb3188ec5001d2352b1cf9503c220250008225b33d70118804713bfb96367d35",
    23: "826f3a973b96b8296061c559e4349115e2897b5ffe7f778a1e8029d99a7a56f9",
    24: "96ecc42003ba944c4982842008f45895a373cb164517394d73f117c67971e7cc",
    25: "78fcf822305328dff0d07a8555c8628f926c7c35851456d405296d5f4879ab06",
    26: "5cf01b70dc380ef70f85bb551524b5f32974cd108922cbd6c2f019bb3fb8cd7a",
    27: "6afb3c788379ef9c9dfe9677f372a56e4796d559e106c416fe041e4901c6fedc",
    28: "e07c59dc4ab7fd33c6d314fdb345ee02a87b2a26022a4265a262b5f638d56a74",
    29: "30c622828e867c776938dd1f9a17aea905447df7d7f9b95439f8c6d51feec0d2",
    30: "e947af49c064284d01d480379faa06ee3ffa46623de0c3ca9bf9ddbe4fa4f956",
    31: "4203499b0eeeb09637b61cc9d649ba5b4b1917bbf6660f8995fd85a8e512cf50",
    32: "e4356b0f923174e694d5739e9ef4e8634a7a5d25c0aecbf89269041fb1a1adef",
    33: "cf0fb1bdadd6bec3123bc2c122fb130c0ba573faff4a4398aa11fa8fb8366fae",
    34: "e193bde20773543f24aa9da87b9bf05a75dcee282043640e05b8b3603f46310c",
    35: "e3bc559acc5caef3539c5f57e82fae1cbcfc50f2daadac7ad63e2810bc935a12",
    36: "eaf604f27d769e76e70522756a9a6caa3d3ad2bee141282e3aa684936c62ab7c",
    37: "4b7f9fdf6a3aaac30d5d9083246ae33070b150ea3920953b77103cdab2021e22",
    38: "0e569904fcf1a95c93b80cc928db65f03564660ebcc465777a68554cbb68ce55",
    39: "0b8b938d16fb3fb08f7b31780d0ff30cb2545f1ac08edbbf8938120d413d57a7",
    40: "b5e99e3a30e8b91e2393e90a86aee8e233e34014d7ee82b4c954e910dc2f34bf",
    41: "2416086a4539db22731263f0da5a061b028558587547ad4ff985cff5082f0ae6",
    42: "b0dff504137e779a26ed64b1afcc83ee5ff108d422c314a0318cf26b39a6faba",
    43: "b7afd1da5589ebf9ec11ae17f18c6cb8f0af138012183d74978025c6c0ecf49f",
    44: "a2576d959f996a04fa121466f1d7af60d6b27ef02323074cf6a0bbb380892313",
    45: "112edc0074fd0d6a0386daed4c2593677c99baef42bef450d6505ad0a4d0f92f",
    46: "fd9678c2947f8105f9e65a2123fdc10e9f2f8d985322febf291b436ddebccc04",
    47: "abae62e8fd123e7b06ad2f12199f2ce3bf746dca5d8754e694a78dc319f1da6b",
    48: "4cdb05282a288c9826a0339efcd00ac8d02a06cb43f82dfe36975d8ce5c4e680",
    49: "a1076ebb18b347f4b6986255c672f862795b1664f3bf39e9a530bccf4cba3898",
    50: "4389d8e99600cf452c2cc21c83945a827fcccce827b60231a50733e93da829cf",
    51: "3d65eee2a81d4ddfa167891a0ec013fca3036f26452c064bcb46190b46710abc",
    52: "dbd8acaf267e6d29fc63eeeb246689c94b26a2b7c544dca32f960ea0a699b640",
    53: "75dff673bfb294287ecb8181c78c99bb51a4fb5787451f74a8bf8d0470b38955",
    54: "c2126c09c2ed7e676b61e39249d33ea010466ca00c6123cb97270094f264aff8",
    55: "8f16b8c52c77eaa7194eeab1a3dd1243fa51074c4467589286c99bc154b24f90",
    56: "9019cc7aea90b661b7910af72eda52b782a8f379b79cf2b03c753d29f5acabfc",
    57: "69ef26c8b05e9975501724f967c08409ead0623e07394ad5565941dc21748fb3",
    58: "fdb755f1e20a2b827245008727ca23909e72dade6437053dc0b3ed140aa9912e",
    59: "1990314150d3ab06dba6ef6d71a2728f86f0033fa50a821cde59e6dd2f90db63",
    60: "c715ca1ef670c591bc1c8374a116f7914b3f8d6cae2e9dd5d181cab33818fa17",
    61: "b8690fb8ed2207930c8a92af9082be12ae8afea32f71f5083f19f3b93320c3d2",
    62: "68c9143556bb432957fdca00391b1323dcf5811eaafed4c0a2324376a5f8f9b9",
    63: "fca19bc69cdf1ef6475b1d13eef2258e26186262977b509f3338e828a689aa8d",
    64: "0f47544014980aeb8d8a5bb3fca9629dba5da285a14ee40796a8a8a4345b479d",
    65: "43719578bdb703b8dc371050ed30e1c7ec8ab0945b40897be9ba8d237e67c222",
    66: "292860484e3404f75e6266864bc1784de05b1986f56c52aa59e9423bba649d2e",
    67: "71e76081ae775aff55370816cff1a1fd0ce15b0807314e73ea78dc838999b0e9",
    68: "0bbbd098ded585471bf207e7947550eba6475d7fa3b58233d1bc46378b6ba497"}


def chunk_path(d, i):
    return os.path.join(d, "c%03d_onsets.txt" % i)


def verify(path, i):
    """Return (ok, message). Checks line count, line shape and the banked hash."""
    with open(path, "rb") as fh:
        data = fh.read()
    lines = data.decode().splitlines()
    if len(lines) != CHUNK:
        return False, "line count %d, expected %d" % (len(lines), CHUNK)
    for j, line in enumerate(lines):
        t = line.split()
        if len(t) != 10 or t[0] != "sample" or t[2] != "onset" or t[4] != "status" or t[6] != "steps" or t[8] != "disp":
            return False, "line %d malformed: %r" % (j, line[:60])
        if int(t[1]) != j:
            return False, "line %d has sample index %s" % (j, t[1])
    h = hashlib.sha256(data).hexdigest()
    if i in REFERENCE_SHA256 and h != REFERENCE_SHA256[i]:
        return False, "sha256 %s does not match the banked reference %s" % (h, REFERENCE_SHA256[i])
    return True, h


def run_chunk(d, i, binary):
    os.makedirs(d, exist_ok=True)
    path = chunk_path(d, i)
    tmp = path + ".part"
    t0 = time.time()
    with open(tmp, "w") as fh:
        r = subprocess.run([binary, str(W), str(H), str(DENSITY_PCT), str(CHUNK),
                            str(SEED + i), str(CAP), "104", "finite", "4000000", "RL"],
                           stdout=fh, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        os.remove(tmp)
        return False, "sampler exited %d: %s" % (r.returncode, r.stderr.strip()[:200])
    ok, msg = verify(tmp, i)
    if not ok:
        os.remove(tmp)
        return False, msg
    os.replace(tmp, path)
    with open(path + ".sha256", "w") as fh:
        fh.write("%s  %s\n" % (msg, os.path.basename(path)))
    print("chunk %d banked in %.0f s, sha256 %s" % (i, time.time() - t0, msg))
    return True, msg


def summarise(d):
    ons = []
    capped = nt = bad = 0
    landed = 0
    for i in range(CHUNKS):
        p = chunk_path(d, i)
        if not os.path.exists(p):
            continue
        ok, msg = verify(p, i)
        if not ok:
            print("WARNING: chunk %d fails verification: %s" % (i, msg))
            bad += 1
            continue
        landed += 1
        for line in open(p):
            t = line.split()
            st = int(t[5])
            if st == 0: ons.append(int(t[3]))
            elif st == 1: capped += 1
            else: nt += 1
    return landed, ons, capped, nt, bad


def status(d):
    landed, ons, capped, nt, bad = summarise(d)
    print("chunks verified %d of %d   draws %s of %s   directory %s"
          % (landed, CHUNKS, "{:,}".format(len(ons) + capped + nt), "{:,}".format(CHUNKS * CHUNK), d))
    if bad:
        print("chunks failing verification: %d" % bad)
    if ons:
        ons.sort()
        n = len(ons)
        q = lambda p: ons[min(int(p * n), n - 1)]
        above = sum(1 for v in ons if v > 233232)
        print("certified %s  censored %s  nontravelling %s" % ("{:,}".format(n), "{:,}".format(capped), "{:,}".format(nt)))
        print("median %d  q25 %d  q75 %d  q90 %d  q99 %d" % (q(.5), q(.25), q(.75), q(.9), q(.99)))
        print("largest draw %s (a draw, not a maximum)   draws above 233,232: %d" % ("{:,}".format(ons[-1]), above))


if __name__ == "__main__":
    args = sys.argv[1:]
    d = os.path.join(os.path.expanduser("~"), "k6")
    binary = os.path.join(os.path.dirname(os.path.abspath(__file__)), "onset_s")
    if "--dir" in args:
        k = args.index("--dir"); d = args[k + 1]; del args[k:k + 2]
    if "--binary" in args:
        k = args.index("--binary"); binary = args[k + 1]; del args[k:k + 2]
    cmd = args[0] if args else "status"
    if cmd == "status":
        status(d)
    elif cmd == "run":
        want = int(args[1]) if len(args) > 1 else 1
        if not os.path.exists(binary):
            sys.exit("sampler not found at %s; build it with: gcc -O3 -march=native -o onset_s onset_s.c -lm" % binary)
        ran = 0
        for i in range(CHUNKS):
            if os.path.exists(chunk_path(d, i)):
                ok, msg = verify(chunk_path(d, i), i)
                if ok:
                    continue
                print("chunk %d exists but fails verification (%s); stopping" % (i, msg))
                sys.exit(1)
            ok, msg = run_chunk(d, i, binary)
            if not ok:
                print("chunk %d FAILED: %s -- not banked, stopping" % (i, msg))
                sys.exit(1)
            ran += 1
            if ran >= want:
                break
        status(d)
    else:
        print(__doc__)
