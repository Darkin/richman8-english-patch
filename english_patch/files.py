"""Reading and writing the game's text files and texture archives."""
import os
import struct

TEXT_KEY = b'seowk48h'
UI_KEY = b'rich8ui'


def data_path(*parts):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), *parts)


def data_lines(name):
    with open(data_path('text', name), encoding='utf-8') as f:
        return [l for l in f.read().split('\n') if l]


def unscramble(b, key):
    return bytes((c - key[i % len(key)]) & 255 for i, c in enumerate(b))


def scramble(b, key):
    return bytes((c + key[i % len(key)]) & 255 for i, c in enumerate(b))


def read_text(b):
    return unscramble(b, TEXT_KEY).decode('gbk').split('\n')


def write_text(lines):
    return scramble('\n'.join(lines).encode('gbk'), TEXT_KEY)


class Archive:
    """texNNNN.dat: a 20 byte header, an index of (name length, offset, size, 0), then name + data."""

    def __init__(self, path):
        self.path = path
        self.entries = {}
        with open(path, 'rb') as f:
            self.header = struct.unpack('<5I', f.read(20))
            index = f.read(self.header[3] * 16)
            for i in range(self.header[3]):
                name_len, offset, size, _ = struct.unpack_from('<4I', index, i * 16)
                f.seek(offset)
                self.entries[f.read(name_len)] = (offset + name_len, size)

    def read(self, name):
        offset, size = self.entries[name]
        with open(self.path, 'rb') as f:
            f.seek(offset)
            return f.read(size)

    def pack(self, contents):
        offset = 20 + 16 * len(contents)
        index, body = b'', []
        for name, data in contents.items():
            index += struct.pack('<4I', len(name), offset, len(data), 0)
            body += [name, data]
            offset += len(name) + len(data)
        h = self.header
        return struct.pack('<5I', h[0], h[1], offset, len(contents), h[4]) + index + b''.join(body)
