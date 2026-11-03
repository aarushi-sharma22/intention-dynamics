"""A read-only file over HTTP range requests, so that h5py can open a remote NWB file (D-201).

Nothing read is written to disk. Blocks are kept in memory, least recently used first out, and
the object counts the requests it sent and the bytes it received, so that every streamed pass
can report its transfer against the estimate it was set by (D-203). It began as the MAP scout's
reader (`docs/bio/scouting_chen2024_map.md`, S5).
"""

from __future__ import annotations

import io
from collections import OrderedDict

import requests

BLOCK = 256 * 1024
MAX_BLOCKS = 1024
TIMEOUT_S = 120


class RangeFile(io.RawIOBase):
    """The remote file at ``url`` of ``size`` bytes, read in blocks of ``block`` bytes."""

    def __init__(self, url: str, size: int, block: int = BLOCK, max_blocks: int = MAX_BLOCKS):
        super().__init__()
        self.url, self.size, self.block, self.max_blocks = url, size, block, max_blocks
        self.pos = 0
        self.cache: OrderedDict[int, bytes] = OrderedDict()
        self.http = requests.Session()
        self.requests = 0
        self.bytes = 0

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, offset: int, whence: int = io.SEEK_SET) -> int:
        if whence == io.SEEK_SET:
            self.pos = offset
        elif whence == io.SEEK_CUR:
            self.pos += offset
        else:
            self.pos = self.size + offset
        return self.pos

    def _fetch(self, first: int, last: int) -> None:
        start = first * self.block
        end = min((last + 1) * self.block, self.size) - 1
        got = self.http.get(self.url, headers={"Range": f"bytes={start}-{end}"}, timeout=TIMEOUT_S)
        if got.status_code != 206:
            raise OSError(f"range request answered {got.status_code}")
        data = got.content
        self.requests += 1
        self.bytes += len(data)
        for b in range(first, last + 1):
            self.cache[b] = data[(b - first) * self.block : (b - first + 1) * self.block]
            self.cache.move_to_end(b)
        while len(self.cache) > self.max_blocks:
            self.cache.popitem(last=False)

    def read(self, n: int | None = -1) -> bytes:
        if n is None or n < 0:
            n = self.size - self.pos
        n = max(0, min(n, self.size - self.pos))
        if n == 0:
            return b""
        first, last = self.pos // self.block, (self.pos + n - 1) // self.block
        missing = [b for b in range(first, last + 1) if b not in self.cache]
        i = 0
        while i < len(missing):
            j = i
            while j + 1 < len(missing) and missing[j + 1] == missing[j] + 1:
                j += 1
            self._fetch(missing[i], missing[j])
            i = j + 1
        buf = b"".join(self.cache[b] for b in range(first, last + 1))
        offset = self.pos - first * self.block
        out = buf[offset : offset + n]
        self.pos += len(out)
        return out

    def readinto(self, b: bytearray | memoryview) -> int:  # type: ignore[override]
        data = self.read(len(b))
        b[: len(data)] = data
        return len(data)
