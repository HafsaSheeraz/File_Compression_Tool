import os
import time
import math
from collections import Counter
import heapq
import json

# =============================================================
#                UTILS & ENTROPY/FILE TYPE CHECK
# =============================================================

def is_already_compressed(filename):
    compressed_exts = [
        '.zip', '.gz', '.bz2', '.rar', '.png', '.jpg', '.jpeg',
        '.mp3', '.mp4', '.huff', '.rle', '.comb.bin'
    ]
    ext = os.path.splitext(filename)[1].lower()
    return ext in compressed_exts

def estimate_entropy(data):
    if not data:
        return 0
    freq = Counter(data)
    total = len(data)
    ent = -sum((c/total)*math.log2(c/total) for c in freq.values())
    return ent

def print_progress(current, total, prefix="Progress"):
    percent = int(current/total * 100) if total else 100
    bar = ('#' * (percent // 5)).ljust(20)
    print(f"\r{prefix}: [{bar}] {percent}%", end="", flush=True)

def log_results(logfile, record):
    try:
        if os.path.exists(logfile):
            with open(logfile, "r") as f:
                data = json.load(f)
        else:
            data = []
    except Exception:
        data = []
    data.append(record)
    with open(logfile, "w") as f:
        json.dump(data, f, indent=2)

# ============================================================
#                OPTIMIZED RLE COMPRESSOR
# ============================================================

def rle_compress(text):
    if not text:
        return ""
    result = []
    prev = text[0]
    count = 1
    for char in text[1:]:
        if char == prev:
            count += 1
        else:
            if count >= 3:
                result.append(f"#{count}{prev}")
            else:
                result.append(prev * count)
            prev = char
            count = 1
    if count >= 3:
        result.append(f"#{count}{prev}")
    else:
        result.append(prev * count)
    return "".join(result)

def rle_compress_file(input_file, output_file, chunk_size=4096, show_progress=False):
    start = time.time()
    original_size = os.path.getsize(input_file)
    with open(input_file, "r", encoding="utf-8") as fin, open(output_file, "w", encoding="utf-8") as fout:
        total = original_size
        done = 0
        while True:
            chunk = fin.read(chunk_size)
            if not chunk:
                break
            comp_chunk = rle_compress(chunk)
            fout.write(comp_chunk)
            done += len(chunk.encode('utf-8'))
            if show_progress:
                print_progress(done, total, prefix="RLE Comp")
    compressed_size = os.path.getsize(output_file)
    ratio = (1 - compressed_size / original_size) * 100 if original_size else 0
    return {
        "original": original_size,
        "compressed": compressed_size,
        "ratio": ratio,
        "time": time.time() - start,
        "filename": input_file
    }

# ============================================================
#                  HUFFMAN CODING
# ============================================================

class HuffmanNode:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None
    def __lt__(self, other):
        return self.freq < other.freq

def calculate_frequency_large_file(input_file, chunk_size=4096):
    frequency = Counter()
    with open(input_file, "r", encoding="utf-8") as fin:
        while True:
            chunk = fin.read(chunk_size)
            if not chunk:
                break
            frequency.update(chunk)
    return frequency

def build_huffman_tree_from_freq(frequency):
    heap = [HuffmanNode(ch, fr) for ch, fr in frequency.items()]
    heapq.heapify(heap)
    if not heap:
        return None
    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        new_node = HuffmanNode(None, left.freq + right.freq)
        new_node.left = left
        new_node.right = right
        heapq.heappush(heap, new_node)
    return heap[0]

def generate_codes(root):
    codes = {}
    def _gen(node, curr_code):
        if node is None:
            return
        if node.char is not None:
            codes[node.char] = curr_code
            return
        _gen(node.left, curr_code + "0")
        _gen(node.right, curr_code + "1")
    _gen(root, "")
    return codes

def bitstring_to_bytes(s):
    if not s:
        return b''
    return int(s, 2).to_bytes((len(s) + 7) // 8, byteorder='big')

def huffman_compress_file(input_file, output_file, chunk_size=4096, show_progress=False):
    start = time.time()
    original_size = os.path.getsize(input_file)
    # Phase 1: frequency table
    frequency = calculate_frequency_large_file(input_file, chunk_size=chunk_size)
    if not frequency:
        print("❌ Warning: File is empty or contains no compressible symbols. Skipping Huffman compression.")
        compressed_size = 0
        ratio = 0
        return {
            "original": original_size,
            "compressed": compressed_size,
            "ratio": ratio,
            "time": time.time() - start,
            "filename": input_file
        }
    root = build_huffman_tree_from_freq(frequency)
    codes = generate_codes(root)
    # Phase 2: encode file as bitstring, in chunks
    encoded_parts = []
    done = 0
    with open(input_file, "r", encoding="utf-8") as fin:
        total = original_size
        while True:
            chunk = fin.read(chunk_size)
            if not chunk:
                break
            encoded_parts.append("".join(codes[ch] for ch in chunk))
            done += len(chunk.encode("utf-8"))
            if show_progress:
                print_progress(done, total, prefix="Huff Comp")
    encoded = "".join(encoded_parts)
    binary_data = bitstring_to_bytes(encoded)
    with open(output_file, "wb") as f:
        f.write(binary_data)
    compressed_size = os.path.getsize(output_file)
    ratio = (1 - compressed_size / original_size) * 100 if original_size else 0
    return {
        "original": original_size,
        "compressed": compressed_size,
        "ratio": ratio,
        "time": time.time() - start,
        "filename": input_file
    }
# ============================================================
#          COMBINED MODE  (RLE → Huffman)
# ============================================================

def combined_compress(input_file, output_file, chunk_size=4096, show_progress=False):
    temp_rle = "._temp_rle.txt"
    rle_stats = rle_compress_file(input_file, temp_rle, chunk_size=chunk_size, show_progress=show_progress)
    original_size = rle_stats['original']
    if rle_stats['compressed'] >= original_size:
        h_stats = huffman_compress_file(input_file, output_file, chunk_size=chunk_size, show_progress=show_progress)
        h_stats['original'] = original_size
        os.remove(temp_rle)
        return h_stats
    h_stats = huffman_compress_file(temp_rle, output_file, chunk_size=chunk_size, show_progress=show_progress)
    h_stats['original'] = original_size
    os.remove(temp_rle)
    return h_stats

# ============================================================
#                SMART AUTO MODE + REPORTING
# ============================================================

def auto_mode(input_file, chunk_size=4096, report_file=None):
    if not os.path.exists(input_file) or os.path.getsize(input_file) == 0:
        print(f"Error: {input_file} is missing or empty.")
        return
    if is_already_compressed(input_file):
        print(f"⚠️ Skipping {input_file}: already appears compressed.")
        return
    with open(input_file, "rb") as f:
        sample = f.read(65536)
        ent = estimate_entropy(sample)
        if ent > 7.7:
            print(f"⚠️ High entropy ({ent:.2f}). Compression may be ineffective.")
    rle = rle_compress_file(input_file, "._temp_rle.txt", chunk_size=chunk_size)
    huff = huffman_compress_file(input_file, "._temp_huff.txt", chunk_size=chunk_size)
    combined = combined_compress(input_file, "._temp_combined.bin", chunk_size=chunk_size)

    sizes = {"RLE": rle['compressed'], "Huffman": huff['compressed'], "Combined": combined['compressed']}
    best = min(sizes, key=sizes.get)
    result, outfile = None, None

    if best == "RLE":
        rle_output = f"{input_file}.rle"
        if os.path.exists(rle_output):
            os.remove(rle_output)
        os.replace("._temp_rle.txt", rle_output)
        for tf in ["._temp_huff.txt", "._temp_combined.bin"]:
            if os.path.exists(tf):
                os.remove(tf)
        result = rle
        outfile = rle_output
    elif best == "Huffman":
        huff_output = f"{input_file}.huff"
        if os.path.exists(huff_output):
            os.remove(huff_output)
        os.replace("._temp_huff.txt", huff_output)
        for tf in ["._temp_rle.txt", "._temp_combined.bin"]:
            if os.path.exists(tf):
                os.remove(tf)
        result = huff
        outfile = huff_output
    else:  # Combined
        comb_output = f"{input_file}.comb.bin"
        if os.path.exists(comb_output):
            os.remove(comb_output)
        os.replace("._temp_combined.bin", comb_output)
        for tf in ["._temp_rle.txt", "._temp_huff.txt"]:
            if os.path.exists(tf):
                os.remove(tf)
        result = combined
        outfile = comb_output

    print(f"\n✅ AUTO MODE RESULT\nBest Algorithm Used: {best}\nOriginal Size:   {result['original']} bytes\nCompressed Size: {result['compressed']} bytes\nCompression Ratio: {result['ratio']:.2f}%")
    if report_file:
        result['filename'] = input_file
        result['mode'] = best
        result['output'] = outfile
        log_results(report_file, result)

# ============================================================
#                    MAIN FUNCTION
# ============================================================
from concurrent.futures import ThreadPoolExecutor

def batch_compress(folder, mode="auto", report_file="batch_log.json", max_workers=4):
    files_to_process = []
    for root, dirs, files in os.walk(folder):
        for fname in files:
            fpath = os.path.join(root, fname)
            if os.path.getsize(fpath) == 0 or is_already_compressed(fpath):
                continue
            files_to_process.append(fpath)
    def compress_file(fpath):
        print(f"\n--- Processing file: {fpath}")
        if mode == "rle":
            return rle_compress_file(fpath, f"{fpath}.rle")
        elif mode == "huffman":
            return huffman_compress_file(fpath, f"{fpath}.huff")
        elif mode == "combined":
            return combined_compress(fpath, f"{fpath}.comb.bin")
        elif mode == "auto":
            auto_mode(fpath, report_file=report_file)
        return None
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(compress_file, files_to_process))
    print("Batch compress completed (parallel).")

if __name__ == "__main__":
    print("\n=== FILE COMPRESSION TOOL ===")
    print("1. RLE Compression")
    print("2. Huffman Compression")
    print("3. Combined Compression (RLE + Huffman)")
    print("4. Auto Select Best Mode")
    print("5. Batch Compress Folder")
    print("6. Exit")

    try:
        choice = int(input("\nEnter your choice (1-6): "))
    except Exception:
        print("Invalid input. Exiting."); exit(1)
    if choice == 6:
        exit(0)

    if choice in [1,2,3,4]:
        input_file = input("Enter file name (with path): ").strip()
        if not os.path.exists(input_file):
            print("File does not exist.")
        elif is_already_compressed(input_file):
            print("Skipping file: already appears compressed (or previously compressed by this tool).")
        elif os.path.getsize(input_file) == 0:
            print("Skipping empty file.")
        else:
            if choice == 1:
                result = rle_compress_file(input_file, f"{input_file}.rle", show_progress=True)
                print(f"\n✅ RLE Compression Result\nOriginal Size:   {result['original']} bytes\nCompressed Size: {result['compressed']} bytes\nCompression Ratio: {result['ratio']:.2f}%")
                log_results("compression_log.json", result)
            elif choice == 2:
                result = huffman_compress_file(input_file, f"{input_file}.huff", show_progress=True)
                print(f"\n✅ Huffman Compression Result\nOriginal Size:   {result['original']} bytes\nCompressed Size: {result['compressed']} bytes\nCompression Ratio: {result['ratio']:.2f}%")
                log_results("compression_log.json", result)
            elif choice == 3:
                result = combined_compress(input_file, f"{input_file}.comb.bin", show_progress=True)
                print(f"\n✅ Combined Compression Result\nOriginal Size:   {result['original']} bytes\nCompressed Size: {result['compressed']} bytes\nCompression Ratio: {result['ratio']:.2f}%")
                log_results("compression_log.json", result)
            elif choice == 4:
                auto_mode(input_file, report_file="compression_log.json")
    elif choice == 5:
        folder = input("Enter folder path to batch compress: ").strip()
        mode = input("Mode (rle/huffman/combined/auto) [default:auto]: ").strip()
        if not mode: mode = "auto"
        batch_compress(folder, mode=mode, report_file="batch_log.json")
        print("Batch compress completed.")

    print("\nCompression log written to compression_log.json")