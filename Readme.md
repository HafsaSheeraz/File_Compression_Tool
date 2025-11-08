# File Compression Tool

A command-line Python program to compress files using:
- Run-Length Encoding (RLE)
- Huffman Coding
- Combined (RLE + Huffman)
- "Auto" mode to pick the best compressor

> **NOTE:** This tool is designed for plain text files only (.txt, .csv, etc).  
> Binary and already-compressed files (such as .zip, .jpg, .mp3, .huff, .rle, etc.) are automatically skipped.

---

## Features

- **RLE Compression:** Best for highly repetitive text.
- **Huffman Compression:** Efficient, universal text compressor.
- **Combined Compression:** Uses RLE, then Huffman, for optimal results on compressible text.
- **Auto Mode:** Benchmarks all strategies and chooses the method that yields the smallest file.
- **Batch Mode:** Compresses all eligible files in a user-specified folder.
- **Entropy Analysis:** Warns when the file has high entropy and is not likely to compress well.
- **Progress Bar:** Shows progress for larger files.
- **Result Logging:** Writes stats and results to JSON files for traceability and reporting.
- **Automatic Skip:** Ignores files which are already compressed or empty, based on extension.

---

## Requirements

- Python 3.6 or higher

No external Python dependencies are required.

---

## Quick Start

1. **Download or Clone the Project**

   Place `compressor.py` in your working folder.

2. **Place Text Files**

   Place your `.txt` files (or other supported plain text) in a folder.

3. **Run the Program**

   python compressor.py
   You will see a menu:

   === FILE COMPRESSION TOOL ===
   1. RLE Compression
   2. Huffman Compression
   3. Combined Compression (RLE + Huffman)
   4. Auto Select Best Mode
   5. Batch Compress Folder
   6. Exit
   

## How to Use the Menu

- **Options 1–4:** Compress a single file (prompt for filename).
  - You must provide a path to a supported (plain text) file.
  - Already-compressed formats (e.g. .zip, .jpg, .huff, .rle, .comb.bin) are skipped automatically.

- **Option 5:** Compress ALL eligible files in a folder.
  - You will be prompted for the folder path.
  - You can choose compression mode: rle, huffman, combined, or auto.

- **Output files** will be saved as `.rle`, `.huff`, `.comb.bin` according to the chosen mode.

---

## Output & Logging

- **Compressed files:** Named by appending `.rle`, `.huff`, or `.comb.bin` to the original filename.
- **Results log:** Each compression's statistics recorded in `compression_log.json` for single file mode, and in `batch_log.json` for batch mode.
- **Sample log entry:**

```json
[
  {
    "original": 3378,
    "compressed": 1878,
    "ratio": 40.40,
    "time": 0.0055,
    "filename": "sample.txt",
    "mode": "Combined",
    "output": "sample.txt.comb.bin"
  }
]
```

---

## Advanced Info

- **Skipped Files:** Files that are empty or recognized as already compressed by extension are skipped and not processed.
- **Progress Bar:** Appears for multi-chunk operations (large files).

### ⚠ Limitations

- **Decompression is NOT supported.** Tool is for compression only.
- **Only processes text files.**
- **No support for Huffman decompression (tree serialization not implemented).**
- **Compressed files produced by this tool should not be used as input to this tool again.**

---

## Troubleshooting

- **FileNotFoundError:** Make sure the file/folder exists and path is correct.
- **Skipping files:** If the tool skips a file, check its extension and ensure it's plain text and not already compressed.
- **UnicodeDecodeError:** Only use UTF-8 compatible text files.
- **ValueError:** May happen if you try to "compress" very small or invalid files.

---

## Customization / Extension

- Add more compressed/binary extensions to the `is_already_compressed()` list as needed.
- Use command-line arguments and flags for more automation.
- Integrate with decompression if your project requirements change.

---

## License


---

## Contributors

- 