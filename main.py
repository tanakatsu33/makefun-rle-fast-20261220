from os import listdir


def encode(s: bytes) -> bytes:
    n = len(s)
    sample = s[:4096]
    repeats = sum(sample[i] == sample[i - 1] for i in range(1, len(sample)))

    # Uniform long inputs need only one character and a decimal count.
    if repeats == len(sample) - 1 and n > 4096 and s == s[:1] * n:
        return s[:1] + str(n).encode()

    # Mostly singleton inputs start interleaved; collapse every longer run.
    if n > 20000 and repeats < 0.06 * len(sample):
        t = bytearray(2 * n)
        t[0::2] = s
        t[1::2] = b"1" * n
        import re

        pairs = [[bytes((c, 48 + k)) for k in range(10)] for c in range(97, 123)]

        def collapse(m):
            k = len(m.group()) >> 1
            letter = m.group(1)
            if k < 10:
                return pairs[letter[0] - 97][k]
            return letter + str(k).encode()

        return re.compile(rb"([a-z])1\1(?:1\1)*1").sub(collapse, t)

    # General inputs use one pass and cached encodings for short runs.
    digits = [str(k).encode() for k in range(32)]
    PAIR = [[bytes((c,)) + count for count in digits] for c in range(97, 123)]
    out = []
    append = out.append
    prev = s[0]
    cnt = 1
    for c in s[1:]:
        if c == prev:
            cnt += 1
        else:
            append(PAIR[prev - 97][cnt] if cnt < 32 else bytes((prev,)) + str(cnt).encode())
            prev = c
            cnt = 1
    append(PAIR[prev - 97][cnt] if cnt < 32 else bytes((prev,)) + str(cnt).encode())
    return b"".join(out)


if __name__ == "__main__":
    name = next(name for name in listdir("/input") if name.endswith(".in"))
    with open("/input/" + name, "rb") as source:
        s = source.read().rstrip(b"\r\n")
    with open("/output/" + name[:-3] + ".out", "wb") as target:
        target.write(encode(s) + b"\n")
