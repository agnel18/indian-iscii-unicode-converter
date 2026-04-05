# Indian ISCII → Unicode Converter

Convert **ISCII-encoded** and **WX-transliterated** Indian language frequency word lists from [LTRC, IIIT Hyderabad](https://ltrc.iiit.ac.in/) to **Unicode** (Excel + UTF-8 text).

## Why This Exists

The Language Technologies Research Centre (LTRC) at IIIT Hyderabad hosts [high-frequency word lists](https://ltrc.iiit.ac.in/ltrc/internal/nlp/corpus/) for 10 Indian languages as `.frq` files. These files use two legacy encodings that **no modern text editor, browser, or spreadsheet can read correctly**:

| Encoding | Standard | Languages |
|----------|----------|-----------|
| **ISCII** | IS 13194:1991 — Indian Script Code for Information Interchange | Assamese, Bengali, Kannada, Malayalam, Marathi, Oriya, Punjabi, Tamil |
| **WX** | IIIT Hyderabad romanization scheme | Hindi, Telugu |

If you download these files and open them, you'll see **garbled text** — not because the files are corrupted, but because the encoding is obsolete. Browsers may further corrupt the files by saving them as UTF-16 instead of preserving the raw bytes.

This converter decodes both ISCII and WX formats into proper Unicode and outputs clean, usable frequency lists.

## What is ISCII?

[ISCII (IS 13194:1991)](https://en.wikipedia.org/wiki/Indian_Script_Code_for_Information_Interchange) is a single-byte encoding standard for Indian scripts. It maps bytes `0xA0–0xFF` to script-specific characters. The key insight is that **all Indian scripts share the same byte positions** for phonetically equivalent characters — only the Unicode base offset changes per script:

| Script | Unicode Block Start | Used By |
|--------|-------------------|---------|
| Devanagari | U+0900 | Marathi |
| Bengali | U+0980 | Bengali, Assamese (with ৰ/ৱ overrides) |
| Gurmukhi | U+0A00 | Punjabi |
| Oriya | U+0B00 | Oriya |
| Tamil | U+0B80 | Tamil (collapses voiced/aspirated → base consonants) |
| Kannada | U+0C80 | Kannada |
| Telugu | U+0C00 | Telugu |
| Malayalam | U+0D00 | Malayalam |

## What is WX Transliteration?

[WX notation](https://en.wikipedia.org/wiki/WX_notation) is an ASCII romanization scheme developed at IIIT Hyderabad. It uses case to distinguish phonetic features: lowercase = unaspirated (`k`=Ka, `g`=Ga), uppercase = aspirated (`K`=Kha, `G`=Gha). The Hindi and Telugu `.frq` files use this format instead of ISCII.

## Supported Languages

| # | Language | Script | Encoding | Word Count |
|---|----------|--------|----------|------------|
| 1 | Assamese | Bengali (with ৰ/ৱ) | ISCII | 189,856 |
| 2 | Bengali | Bengali | ISCII | 190,835 |
| 3 | Hindi | Devanagari | WX | 127,241 |
| 4 | Kannada | Kannada | ISCII | 346,849 |
| 5 | Malayalam | Malayalam | ISCII | 526,799 |
| 6 | Marathi | Devanagari | ISCII | 210,577 |
| 7 | Oriya | Oriya | ISCII | 158,899 |
| 8 | Punjabi | Gurmukhi | ISCII | 102,249 |
| 9 | Tamil | Tamil | ISCII | 452,877 |
| 10 | Telugu | Telugu | WX | 634,079 |

**Total: 2,940,261 words across 10 languages.**

## Usage

### Requirements

- Python 3.7+
- `openpyxl` (for Excel output)

```bash
pip install openpyxl
```

### Convert All Languages

```bash
python convert_all_indian.py
```

This reads every `.frq` file in the same directory and produces two output files per language:

| Output | Format | Description |
|--------|--------|-------------|
| `{Language}_LTRC_Frequency.xlsx` | Excel | 3 columns: Rank, Frequency, Word |
| `{Language}_LTRC_Frequency.txt` | UTF-8 text | Tab-separated: Frequency → Word |

### Output Sample (Tamil, top 10)

| Rank | Frequency | Word |
|------|-----------|------|
| 1 | 282,956 | ஒரு |
| 2 | 155,610 | என்று |
| 3 | 141,498 | வேண்டும் |
| 4 | 136,602 | இந்த |
| 5 | 129,498 | என்ற |
| 6 | 125,456 | அல்லது |
| 7 | 116,414 | கொண்டு |
| 8 | 113,838 | பல |
| 9 | 113,068 | ஆனால் |
| 10 | 110,476 | அவர் |

## Repository Contents

```
├── convert_all_indian.py          # Universal ISCII + WX → Unicode converter
├── assamese.frq                   # Raw source files from LTRC
├── bengali.frq                    #   (ISCII or WX encoded)
├── hindi.frq
├── kannada.frq
├── malayalam.frq
├── marathi.frq
├── oriya.frq
├── punjabi.frq
├── tamil.frq
├── telugu.frq
├── {Language}_LTRC_Frequency.xlsx  # Converted Unicode output (Excel)
└── {Language}_LTRC_Frequency.txt   # Converted Unicode output (text)
```

## Known Issues

- **Telugu data contains noise** — some words have numerical characters mixed in (e.g., "A0", "A1127"). This is a known issue with the source data; [LTRC's page](https://ltrc.iiit.ac.in/ltrc/internal/nlp/corpus/) warns: *"Some words are having numerical characters mixed with them, please ignore such words."*
- **Tamil lacks voiced/aspirated consonants** — ISCII encodes voiced/aspirated variants (Kha, Ga, Gha, etc.) that don't exist in Tamil. The converter maps these to the corresponding base consonant (Kha/Ga/Gha → Ka, etc.), matching standard Tamil orthography.
- **Assamese uses Bengali Unicode block** — Assamese shares the Bengali Unicode range (U+0980) but uses two unique characters: ৰ (Ra, U+09F0) and ৱ (Wa, U+09F1). The converter handles these overrides.
- **WX word-final consonants** — In WX transliteration, if a word ends with a consonant letter without an explicit vowel, a halant (virama) is appended. This follows the WX convention where inherent 'a' must be written explicitly.

## Data Source & Attribution

The `.frq` source files are from:

> **Language Technologies Research Centre (LTRC)**
> International Institute of Information Technology, Hyderabad (IIIT-H)
> https://ltrc.iiit.ac.in/ltrc/internal/nlp/corpus/

The frequency lists were compiled from corpora managed by LTRC. The original files are publicly hosted for download on the LTRC website.

The converter code in this repository is released under the [MIT License](LICENSE). The `.frq` data files are redistributed from LTRC's publicly accessible servers for preservation and usability — LTRC's website states "© Copyright LTRC. All Rights Reserved."

## How It Works

The converter uses a **table-driven approach**:

1. **ISCII files**: Each byte in the `0xA0–0xFF` range is mapped to a Unicode codepoint using `script_base_offset + character_offset`. Per-script overrides handle exceptions (e.g., Tamil consonant collapsing, Assamese ৰ/ৱ).

2. **WX files**: Each ASCII character or character sequence is mapped to the corresponding Unicode character. The parser tracks consonant/vowel state to correctly insert matras (vowel signs) vs. independent vowels, and halants (virama) for consonant clusters.

3. **Frequency parsing**: The `.frq` format is `frequency word` pairs, sometimes multiple per line. The parser handles both layouts.
