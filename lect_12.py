import heapq
import math
from collections import Counter
from pathlib import Path

FILES = {
    "TXT": r"C:\Users\akmal\Downloads\master_and_margo.txt",
    "PY": r"C:\Users\akmal\Desktop\информатика\pythonProject6\1.py",
    "CSV": r"C:\Users\akmal\Downloads\submission.csv",
    "LOG": r"C:\Users\akmal\Downloads\system.log",
    "BMP": r"C:\Users\akmal\Downloads\6eaa3da92f7e0b6df710c11808e35b89.bmp",
}

STATIC_DICTIONARIES = {
    "PY": (b"return ", b"def ", b"import ", b"from ", b"    ", b"print("),
    "CSV": (b"scene_id", b"crop_id", b"object_id", b"scene_", b"crop_"),
    "LOG": (b"WARNING", b"ERROR", b"INFO", b"DEBUG"),
}

FOLDER = Path(__file__).resolve().parent
MAX_CODES = 4096

#LZW
def lzw(data):
    dictionary = {bytes([i]): i for i in range(256)}
    codes = []
    phrase = data[:1]

    for value in data[1:]:
        byte = bytes([value])
        new_phrase = phrase + byte

        if new_phrase in dictionary:
            phrase = new_phrase
        else:
            codes.append(dictionary[phrase])
            if len(dictionary) < MAX_CODES:
                dictionary[new_phrase] = len(dictionary)
            phrase = byte

    codes.append(dictionary[phrase])
    result = bytearray()

    # ��� ���� �� 12 ��� �������� �� ����.
    for i in range(0, len(codes) - 1, 2):
        pair = (codes[i] << 12) | codes[i + 1]
        result.extend(pair.to_bytes(3, "big"))

    if len(codes) % 2:
        result.extend(codes[-1].to_bytes(2, "big"))

    return bytes(result)

class Node:
    def __init__(self, freq, symbol=None, left=None, right=None):
        self.freq = freq
        self.symbol = symbol
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.freq < other.freq

def huffman(freqs):
    nodes = []
    for symbol, freq in freqs.items():
        heapq.heappush(nodes, Node(freq, symbol))

    while len(nodes) > 1:
        left = heapq.heappop(nodes)
        right = heapq.heappop(nodes)
        parent = Node(left.freq + right.freq, left=left, right=right)
        heapq.heappush(nodes, parent)
    codes = {}

    def get_codes(node, code):
        if node.symbol is not None:
            codes[node.symbol] = code or "0"
        else:
            get_codes(node.left, code + "0")
            get_codes(node.right, code + "1")

    get_codes(nodes[0], "")

    return codes

def pack_huffman(data):
    codes = huffman(Counter(data))
    bits = "".join(codes[byte] for byte in data)
    padding = (-len(bits)) % 8
    bits += "0" * padding

    result = bytearray(len(codes).to_bytes(2, "big"))
    result.append(padding)

    for byte, code in codes.items():
        result.append(byte)
        result.append(len(code))
        size = (len(code) + 7) // 8
        result.extend(int(code, 2).to_bytes(size, "big"))

    for i in range(0, len(bits), 8):
        result.append(int(bits[i:i + 8], 2))

    return bytes(result)

#12.3
def static_compress(data, phrases):
    result = bytearray()
    position = 0

    while position < len(data):
        for number, phrase in enumerate(phrases, start=1):
            if data.startswith(phrase, position):
                result.extend((255, number))
                position += len(phrase)
                break
        else:
            byte = data[position]
            result.append(byte)
            if byte == 255:
                result.append(0)
            position += 1
    return bytes(result)

def entropy(data):
    h = 0.0
    for count in Counter(data).values():
        p = count / len(data)
        h -= p * math.log2(p)
    return h

def ratio(before, after):
    return f"{len(before) / len(after):.3f}"

def print_table(headers, rows):
    table = [headers] + [tuple(str(value) for value in row) for row in rows]
    widths = [max(len(value) for value in column) for column in zip(*table)]

    for row in table:
        cells = [value.ljust(width) for value, width in zip(row, widths)]
        print(" | ".join(cells))


def main():
    original = {kind: Path(address).read_bytes() for kind, address in FILES.items()}

    results = FOLDER / "results"
    results.mkdir(exist_ok=True)

    rows_lzw = []
    rows_huffman = []

    for kind, data in original.items():
        #12.1 LZW
        compressed = lzw(data)
        (results / f"{kind.lower()}.lzw").write_bytes(compressed)
        h_lzw = f"{entropy(compressed):.3f}"
        rows_lzw.append((
            kind, len(data), len(compressed),
            f"{entropy(data):.3f}", h_lzw,
            ratio(data, compressed),
        ))

        #12.2 Хаффман
        combined = pack_huffman(compressed)
        (results / f"{kind.lower()}.lzw.huff").write_bytes(combined)

        huffman_only = pack_huffman(data)
        (results / f"{kind.lower()}.huff").write_bytes(huffman_only)

        rows_huffman.append((
            kind, len(compressed), len(combined),
            h_lzw, f"{entropy(combined):.3f}",
            ratio(compressed, combined), ratio(data, combined),
            ratio(data, huffman_only),
        ))

    print("\n12.1 LZW")
    print_table(
        ("Тип", "Байт до", "Байт после LZW", "H до", "H после LZW", "K LZW"),
        rows_lzw,
    )

    print("\n12.2 LZW + Хаффман")
    print_table(
        ("Тип", "Байт после LZW", "Байт после двух этапов",
         "H после LZW", "H после двух этапов",
         "K второго этапа", "K общий", "K только Хаффман"),
        rows_huffman,
    )

    rows_static = []

    for kind, phrases in STATIC_DICTIONARIES.items():
        data = original[kind]
        compressed = static_compress(data, phrases)
        (results / f"{kind.lower()}.static").write_bytes(compressed)
        rows_static.append((
            kind, len(data), len(compressed),
            f"{entropy(data):.3f}", f"{entropy(compressed):.3f}",
            ratio(data, compressed),
        ))

    print("\n12.3. Статический словарь")
    print_table(
        ("Тип", "Байт до", "Байт после", "H до", "H после", "K"),
        rows_static,
    )
if __name__ == "__main__":
    main()
