"""
Universal ISCII & WX → Unicode converter for Indian language .frq files.
Source: LTRC IIIT Hyderabad (https://ltrc.iiit.ac.in)

Handles two encoding formats:
1. ISCII (IS 13194:1991) — Assamese, Bengali, Kannada, Malayalam, Marathi, Oriya, Punjabi, Tamil
2. WX transliteration — Hindi (Devanagari), Telugu

Usage:
    python convert_all_indian.py
"""
import os
import sys

# ============================================================
# ISCII → Unicode mapping
# ============================================================
# ISCII uses the same byte positions for equivalent characters
# across all Indian scripts. Each script has a Unicode base offset.
# Most characters follow: unicode = script_base + offset_table[iscii_byte]
#
# The base offset table maps ISCII byte → offset from script Unicode base.
# Script-specific exceptions are handled via per-script overrides.

ISCII_BASE_OFFSETS = {
    # Vowels
    0xA1: 0x01,  # Chandrabindu
    0xA2: 0x02,  # Anusvara
    0xA3: 0x03,  # Visarga
    0xA4: 0x05,  # Vowel A
    0xA5: 0x06,  # Vowel AA
    0xA6: 0x07,  # Vowel I
    0xA7: 0x08,  # Vowel II
    0xA8: 0x09,  # Vowel U
    0xA9: 0x0A,  # Vowel UU
    0xAA: 0x0B,  # Vowel Vocalic R
    # 0xAB: Short E — script-specific
    0xAC: 0x0F,  # Vowel E
    0xAD: 0x10,  # Vowel AI
    # 0xAE: reserved
    # 0xAF: Short/Candra O — script-specific
    0xB0: 0x13,  # Vowel O
    0xB1: 0x14,  # Vowel AU
    # Consonants
    0xB3: 0x15,  # Ka
    0xB4: 0x16,  # Kha
    0xB5: 0x17,  # Ga
    0xB6: 0x18,  # Gha
    0xB7: 0x19,  # Nga
    0xB8: 0x1A,  # Cha
    0xB9: 0x1B,  # Chha
    0xBA: 0x1C,  # Ja
    0xBB: 0x1D,  # Jha
    0xBC: 0x1E,  # Nya
    0xBD: 0x1F,  # Tta (retroflex)
    0xBE: 0x20,  # Ttha
    0xBF: 0x21,  # Dda
    0xC0: 0x22,  # Ddha
    0xC1: 0x23,  # Nna (retroflex)
    0xC2: 0x24,  # Ta (dental)
    0xC3: 0x25,  # Tha
    0xC4: 0x26,  # Da
    0xC5: 0x27,  # Dha
    0xC6: 0x28,  # Na
    # 0xC7: script-specific
    0xC8: 0x2A,  # Pa
    0xC9: 0x2B,  # Pha
    0xCA: 0x2C,  # Ba
    0xCB: 0x2D,  # Bha
    0xCC: 0x2E,  # Ma
    0xCD: 0x2F,  # Ya
    # 0xCE: script-specific
    0xCF: 0x30,  # Ra
    # 0xD0: script-specific (Rra)
    0xD1: 0x32,  # La
    0xD2: 0x33,  # Lla
    # 0xD3: script-specific (Llla/Zha)
    0xD4: 0x35,  # Va
    0xD5: 0x36,  # Sha (palatal)
    0xD6: 0x37,  # Ssa (retroflex)
    0xD7: 0x38,  # Sa (dental)
    0xD8: 0x39,  # Ha
    # Vowel signs (matras)
    0xDA: 0x3E,  # AA matra
    0xDB: 0x3F,  # I matra
    0xDC: 0x40,  # II matra
    0xDD: 0x41,  # U matra
    0xDE: 0x42,  # UU matra
    0xDF: 0x43,  # Vocalic R matra
    # 0xE0: Short E matra — script-specific
    0xE1: 0x47,  # E matra
    0xE2: 0x48,  # AI matra
    # 0xE3: script-specific
    # 0xE4: Short O matra — script-specific
    0xE5: 0x4B,  # O matra
    0xE6: 0x4C,  # AU matra
    0xE8: 0x4D,  # Virama/Halant
    0xE9: 0x3C,  # Nukta
}

# Per-script configuration
# base: Unicode block start
# overrides: ISCII byte → Unicode codepoint (overrides base + offset)
# has_short_eo: whether script has distinct short E/O
SCRIPT_CONFIGS = {
    'devanagari': {
        'base': 0x0900,
        'has_short_eo': False,
        'overrides': {
            0xAB: 0x090D,  # Candra E (no distinct short E)
            0xAE: 0x090D,  # Candra E variant
            0xAF: 0x0911,  # Candra O
            0xC7: 0x0929,  # NNNA (nukta Na)
            0xD0: 0x0931,  # Rra
            0xD3: 0x0934,  # Llla
            0xE0: 0x0945,  # Candra E matra
            0xE3: 0x0945,  # Candra E matra variant
            0xE4: 0x0949,  # Candra O matra
            0xE7: None,    # skip
            0xEF: None,    # ATR code
            0xF0: None,    # EXT code
        }
    },
    'bengali': {
        'base': 0x0980,
        'has_short_eo': False,
        'overrides': {
            0xAB: 0x098F,  # → E (no distinct short E in Bengali)
            0xAE: None,    # skip
            0xAF: 0x0993,  # → O (no distinct short O)
            0xC7: None,    # not used in Bengali
            0xD0: None,    # no Rra
            0xD3: None,    # no Llla
            0xE0: 0x09C7,  # → E matra
            0xE3: None,    # skip
            0xE4: 0x09CB,  # → O matra
            0xE7: None,
            0xEF: None,
            0xF0: None,
        }
    },
    'assamese': {
        'base': 0x0980,  # Assamese uses Bengali block
        'has_short_eo': False,
        'overrides': {
            0xAB: 0x098F,  # → E
            0xAE: None,
            0xAF: 0x0993,  # → O
            0xC7: None,
            0xCF: 0x09F0,  # Assamese RA (ৰ) instead of Bengali RA (র)
            0xD0: None,
            0xD3: None,
            0xD4: 0x09F1,  # Assamese WA (ৱ) instead of Bengali VA
            0xE0: 0x09C7,  # → E matra
            0xE3: None,
            0xE4: 0x09CB,  # → O matra
            0xE7: None,
            0xEF: None,
            0xF0: None,
        }
    },
    'gurmukhi': {
        'base': 0x0A00,
        'has_short_eo': False,
        'overrides': {
            0xAA: None,    # no Vocalic R in Gurmukhi
            0xAB: 0x0A0F,  # → E
            0xAE: None,
            0xAF: 0x0A13,  # → O
            0xC7: None,
            0xD0: None,    # no Rra
            0xD3: None,    # no Llla
            0xD5: None,    # no palatal Sha
            0xD6: None,    # no retroflex Ssa
            0xDF: None,    # no Vocalic R matra
            0xE0: 0x0A47,  # → E matra
            0xE3: None,
            0xE4: 0x0A4B,  # → O matra
            0xE7: None,
            0xE9: None,    # no standard Nukta (has U+0A3C but usage varies)
            0xEF: None,
            0xF0: None,
        }
    },
    'oriya': {
        'base': 0x0B00,
        'has_short_eo': False,
        'overrides': {
            0xAB: 0x0B0F,  # → E
            0xAE: None,
            0xAF: 0x0B13,  # → O
            0xC7: None,
            0xD0: None,    # no Rra
            0xD3: None,    # no standard Llla
            0xD4: 0x0B35,  # VA (or WA U+0B71 — standard VA is more common)
            0xE0: 0x0B47,  # → E matra
            0xE3: None,
            0xE4: 0x0B4B,  # → O matra
            0xE7: None,
            0xEF: None,
            0xF0: None,
        }
    },
    'tamil': {
        'base': 0x0B80,
        'has_short_eo': True,
        'overrides': {
            0xAA: None,    # no Vocalic R
            0xAB: 0x0B8E,  # Short E
            0xAE: None,
            0xAF: 0x0B92,  # Short O
            0xB2: None,    # reserved
            # Tamil lacks voiced/aspirated consonants — map to base form
            0xB4: 0x0B95,  # KHA → KA
            0xB5: 0x0B95,  # GA → KA
            0xB6: 0x0B95,  # GHA → KA
            0xB9: 0x0B9A,  # CHHA → CHA
            0xBB: 0x0B9C,  # JHA → JA
            0xBE: 0x0B9F,  # TTHA → TTA
            0xBF: 0x0B9F,  # DDA → TTA
            0xC0: 0x0B9F,  # DDHA → TTA
            0xC3: 0x0BA4,  # THA → TA
            0xC4: 0x0BA4,  # DA → TA
            0xC5: 0x0BA4,  # DHA → TA
            0xC7: 0x0BA9,  # NNNA (alveolar)
            0xC9: 0x0BAA,  # PHA → PA
            0xCA: 0x0BAA,  # BA → PA
            0xCB: 0x0BAA,  # BHA → PA
            0xCE: 0x0BB0,  # RA variant
            0xD0: 0x0BB1,  # RRA
            0xD3: 0x0BB4,  # LLLA/ZHA
            0xE0: 0x0BC6,  # Short E matra
            0xE3: None,
            0xE4: 0x0BCA,  # Short O matra
            0xE7: None,
            0xE9: 0x0BCD,  # Nukta → Virama (Tamil approximation)
            0xEF: None,
            0xF0: None,
        }
    },
    'kannada': {
        'base': 0x0C80,
        'has_short_eo': True,
        'overrides': {
            0xAB: 0x0C8E,  # Short E
            0xAE: None,
            0xAF: 0x0C92,  # Short O
            0xC7: None,
            0xD0: None,    # no standard Rra
            0xD3: None,    # no Llla
            0xE0: 0x0CC6,  # Short E matra
            0xE3: None,
            0xE4: 0x0CCA,  # Short O matra
            0xE7: None,
            0xEF: None,
            0xF0: None,
        }
    },
    'malayalam': {
        'base': 0x0D00,
        'has_short_eo': True,
        'overrides': {
            0xAB: 0x0D0E,  # Short E
            0xAE: None,
            0xAF: 0x0D12,  # Short O
            0xC7: None,
            0xD0: 0x0D31,  # RRA
            0xD3: 0x0D34,  # LLLA/ZHA
            0xE0: 0x0D46,  # Short E matra
            0xE3: None,
            0xE4: 0x0D4A,  # Short O matra
            0xE7: None,
            0xEF: None,
            0xF0: None,
        }
    },
    'telugu': {
        'base': 0x0C00,
        'has_short_eo': True,
        'overrides': {
            0xAB: 0x0C0E,  # Short E
            0xAE: None,
            0xAF: 0x0C12,  # Short O
            0xC7: None,
            0xD0: 0x0C31,  # RRA
            0xD3: None,
            0xE0: 0x0C46,  # Short E matra
            0xE3: None,
            0xE4: 0x0C4A,  # Short O matra
            0xE7: None,
            0xEF: None,
            0xF0: None,
        }
    },
}


def build_iscii_table(script_name):
    """Build complete ISCII byte → Unicode char mapping for a script."""
    config = SCRIPT_CONFIGS[script_name]
    base = config['base']
    overrides = config.get('overrides', {})
    table = {}

    for byte_val, offset in ISCII_BASE_OFFSETS.items():
        if byte_val in overrides:
            cp = overrides[byte_val]
            if cp is not None:
                table[byte_val] = chr(cp)
            # else: skip this byte
        else:
            table[byte_val] = chr(base + offset)

    # Add overrides for bytes not in base table
    for byte_val, cp in overrides.items():
        if byte_val not in ISCII_BASE_OFFSETS and cp is not None:
            table[byte_val] = chr(cp)

    return table


def decode_iscii(raw_bytes, table):
    """Decode ISCII bytes to Unicode using the given mapping table."""
    result = []
    for b in raw_bytes:
        if b < 0x80:
            result.append(chr(b))
        elif b in table:
            result.append(table[b])
        elif 0xA0 <= b <= 0xFF:
            pass  # skip unmapped ISCII byte
        else:
            result.append(chr(b))
    return ''.join(result)


# ============================================================
# WX Transliteration → Unicode mapping
# ============================================================
# WX is the romanization scheme used by IIIT Hyderabad.
# Each Indian language has its own WX → Unicode mapping,
# but the transliteration scheme is the same structure.

WX_DEVANAGARI_VOWELS = {
    'a': ('\u0905', None),     # अ — independent, inherent (no matra needed)
    'A': ('\u0906', '\u093E'), # आ, ा
    'i': ('\u0907', '\u093F'), # इ, ि
    'I': ('\u0908', '\u0940'), # ई, ी
    'u': ('\u0909', '\u0941'), # उ, ु
    'U': ('\u090A', '\u0942'), # ऊ, ू
    'q': ('\u090B', '\u0943'), # ऋ, ृ
    'e': ('\u090F', '\u0947'), # ए, े
    'E': ('\u0910', '\u0948'), # ऐ, ै
    'o': ('\u0913', '\u094B'), # ओ, ो
    'O': ('\u0914', '\u094C'), # औ, ौ
}

WX_DEVANAGARI_CONSONANTS = {
    'k': '\u0915', 'K': '\u0916', 'g': '\u0917', 'G': '\u0918', 'f': '\u0919',
    'c': '\u091A', 'C': '\u091B', 'j': '\u091C', 'J': '\u091D', 'F': '\u091E',
    't': '\u091F', 'T': '\u0920', 'd': '\u0921', 'D': '\u0922', 'N': '\u0923',
    'w': '\u0924', 'W': '\u0925', 'x': '\u0926', 'X': '\u0927', 'n': '\u0928',
    'p': '\u092A', 'P': '\u092B', 'b': '\u092C', 'B': '\u092D', 'm': '\u092E',
    'y': '\u092F', 'r': '\u0930', 'l': '\u0932', 'v': '\u0935',
    'S': '\u0936', 'R': '\u0937', 's': '\u0938', 'h': '\u0939',
    'L': '\u0933',  # Lla (used in Marathi)
}

WX_DEVANAGARI_SPECIAL = {
    'M': '\u0902',  # Anusvara ं
    'H': '\u0903',  # Visarga ः
    'z': '\u093C',  # Nukta ़
    '~': '\u0901',  # Chandrabindu ँ
    '.': '\u0964',  # Danda (purna viram) ।
}

HALANT_DEVANAGARI = '\u094D'  # ्

# Telugu WX mapping (same structure, Telugu Unicode block)
WX_TELUGU_VOWELS = {
    'a': ('\u0C05', None),
    'A': ('\u0C06', '\u0C3E'),
    'i': ('\u0C07', '\u0C3F'),
    'I': ('\u0C08', '\u0C40'),
    'u': ('\u0C09', '\u0C41'),
    'U': ('\u0C0A', '\u0C42'),
    'q': ('\u0C0B', '\u0C43'),
    'e': ('\u0C0E', '\u0C46'),  # Short E
    'E': ('\u0C0F', '\u0C47'),  # Long E
    'o': ('\u0C12', '\u0C4A'),  # Short O
    'O': ('\u0C13', '\u0C4B'),  # Long O
}

WX_TELUGU_CONSONANTS = {
    'k': '\u0C15', 'K': '\u0C16', 'g': '\u0C17', 'G': '\u0C18', 'f': '\u0C19',
    'c': '\u0C1A', 'C': '\u0C1B', 'j': '\u0C1C', 'J': '\u0C1D', 'F': '\u0C1E',
    't': '\u0C1F', 'T': '\u0C20', 'd': '\u0C21', 'D': '\u0C22', 'N': '\u0C23',
    'w': '\u0C24', 'W': '\u0C25', 'x': '\u0C26', 'X': '\u0C27', 'n': '\u0C28',
    'p': '\u0C2A', 'P': '\u0C2B', 'b': '\u0C2C', 'B': '\u0C2D', 'm': '\u0C2E',
    'y': '\u0C2F', 'r': '\u0C30', 'l': '\u0C32', 'v': '\u0C35',
    'S': '\u0C36', 'R': '\u0C37', 's': '\u0C38', 'h': '\u0C39',
    'L': '\u0C33',  # Lla
    'V': '\u0C35',  # Va variant
}

WX_TELUGU_SPECIAL = {
    'M': '\u0C02',  # Anusvara
    'H': '\u0C03',  # Visarga
    'z': '\u0C3C',  # Nukta (rare in Telugu)
    '~': '\u0C01',  # Chandrabindu
}

HALANT_TELUGU = '\u0C4D'


def wx_to_unicode(word, vowels, consonants, special, halant):
    """Convert a WX-transliterated word to Unicode script."""
    result = []
    i = 0
    prev_was_consonant = False

    while i < len(word):
        ch = word[i]

        if ch in vowels:
            indep, matra = vowels[ch]
            if prev_was_consonant and matra is not None:
                result.append(matra)
            elif prev_was_consonant and matra is None:
                # 'a' after consonant — inherent vowel, nothing to add
                pass
            else:
                result.append(indep)
            prev_was_consonant = False
            i += 1

        elif ch in consonants:
            if prev_was_consonant:
                result.append(halant)
            result.append(consonants[ch])
            prev_was_consonant = True
            i += 1

        elif ch in special:
            result.append(special[ch])
            prev_was_consonant = False
            i += 1

        elif ch.isdigit():
            # Pass through digits
            if prev_was_consonant:
                prev_was_consonant = False
            result.append(ch)
            i += 1

        else:
            # Unknown character — pass through
            if prev_was_consonant:
                prev_was_consonant = False
            result.append(ch)
            i += 1

    # If word ends with a consonant (no following vowel), add halant
    # This handles final consonant clusters.
    # However, in standard Hindi orthography, a word-final consonant
    # keeps its inherent 'a' but it's usually not pronounced (schwa deletion).
    # WX explicitly writes the 'a', so if a word ends in a consonant letter
    # without 'a', it means halant form.
    if prev_was_consonant:
        result.append(halant)

    return ''.join(result)


# ============================================================
# File conversion
# ============================================================

def parse_frq_entries(text):
    """Parse frequency file text into (freq, word) pairs."""
    entries = []
    for line in text.split('\n'):
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        i = 0
        while i < len(parts) - 1:
            try:
                freq = int(parts[i])
                word = parts[i + 1]
                if word:  # skip empty
                    entries.append((freq, word))
                i += 2
            except ValueError:
                i += 1
    return entries


def convert_iscii_file(input_path, script_name, language_name, output_dir):
    """Convert an ISCII-encoded .frq file to Unicode Excel + text."""
    print(f"\n{'='*60}")
    print(f"Converting: {language_name} ({script_name})")
    print(f"  Input: {os.path.basename(input_path)}")

    raw = open(input_path, 'rb').read()

    # Skip BOM if present
    if raw[:2] == b'\xff\xfe':
        print("  WARNING: UTF-16 BOM detected (corrupted copy). Skipping.")
        return None

    table = build_iscii_table(script_name)
    text = decode_iscii(raw, table)
    entries = parse_frq_entries(text)

    print(f"  Parsed: {len(entries):,} word entries")
    return _save_entries(entries, language_name, output_dir)


def convert_wx_file(input_path, language_name, vowels, consonants, special, halant, output_dir):
    """Convert a WX-transliterated .frq file to Unicode Excel + text."""
    print(f"\n{'='*60}")
    print(f"Converting: {language_name} (WX transliteration)")
    print(f"  Input: {os.path.basename(input_path)}")

    with open(input_path, 'r', encoding='ascii', errors='replace') as f:
        text = f.read()

    raw_entries = parse_frq_entries(text)

    # Convert each word from WX to Unicode
    entries = []
    for freq, wx_word in raw_entries:
        unicode_word = wx_to_unicode(wx_word, vowels, consonants, special, halant)
        entries.append((freq, unicode_word))

    print(f"  Parsed: {len(entries):,} word entries")
    return _save_entries(entries, language_name, output_dir)


def _save_entries(entries, language_name, output_dir):
    """Save entries as Excel + UTF-8 text. Returns entry count."""
    if not entries:
        print("  ERROR: No entries parsed!")
        return None

    # Show top 20
    print(f"\n  Top 20 {language_name} words:")
    print(f"  {'Rank':<6} {'Freq':>8}  Word")
    print(f"  {'-'*45}")
    for i, (freq, word) in enumerate(entries[:20], 1):
        print(f"  {i:<6} {freq:>8}  {word}")

    base_name = f"{language_name}_LTRC_Frequency"
    txt_path = os.path.join(output_dir, f"{base_name}.txt")
    xlsx_path = os.path.join(output_dir, f"{base_name}.xlsx")

    # Save UTF-8 text
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write("Frequency\tWord\n")
        for freq, word in entries:
            f.write(f"{freq}\t{word}\n")
    print(f"\n  Saved: {txt_path}")

    # Save Excel
    try:
        import openpyxl
        from openpyxl.styles import Font

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"{language_name} Frequency List"
        ws['A1'] = 'Rank'
        ws['B1'] = 'Frequency'
        ws['C1'] = f'{language_name} Word'

        bold = Font(bold=True)
        for cell in ['A1', 'B1', 'C1']:
            ws[cell].font = bold

        for i, (freq, word) in enumerate(entries, 1):
            ws[f'A{i+1}'] = i
            ws[f'B{i+1}'] = freq
            ws[f'C{i+1}'] = word

        ws.column_dimensions['A'].width = 8
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 30

        wb.save(xlsx_path)
        print(f"  Saved: {xlsx_path}")
    except ImportError:
        print("  WARNING: openpyxl not installed. Excel not saved.")

    return len(entries)


# ============================================================
# Main: Convert all files
# ============================================================

# Map of .frq filename → (conversion type, script/language config)
FILE_MAP = {
    # ISCII files
    'assamese.frq':  ('iscii', 'assamese', 'Assamese'),
    'bengali.frq':   ('iscii', 'bengali', 'Bengali'),
    'kannada.frq':   ('iscii', 'kannada', 'Kannada'),
    'malayalam.frq': ('iscii', 'malayalam', 'Malayalam'),
    'marathi.frq':   ('iscii', 'devanagari', 'Marathi'),
    'oriya.frq':     ('iscii', 'oriya', 'Oriya'),
    'punjabi.frq':   ('iscii', 'gurmukhi', 'Punjabi'),
    'tamil.frq':     ('iscii', 'tamil', 'Tamil'),
    # WX files
    'hindi.frq':     ('wx_hindi', None, 'Hindi'),
    'telugu.frq':    ('wx_telugu', None, 'Telugu'),
}


def main():
    folder = os.path.dirname(os.path.abspath(__file__))

    # Collect which files to convert
    frq_files = [f for f in os.listdir(folder) if f.endswith('.frq')]
    total = 0
    results = {}

    for fname in sorted(frq_files):
        fpath = os.path.join(folder, fname)

        if fname not in FILE_MAP:
            print(f"\n  Skipping unknown file: {fname}")
            continue

        conv_type, script_name, lang_name = FILE_MAP[fname]

        # Skip if we've already converted this language
        if lang_name in results:
            print(f"\n  Skipping duplicate: {fname} ({lang_name} already converted)")
            continue

        if conv_type == 'iscii':
            count = convert_iscii_file(fpath, script_name, lang_name, folder)
        elif conv_type == 'wx_hindi':
            count = convert_wx_file(
                fpath, lang_name,
                WX_DEVANAGARI_VOWELS, WX_DEVANAGARI_CONSONANTS,
                WX_DEVANAGARI_SPECIAL, HALANT_DEVANAGARI,
                folder
            )
        elif conv_type == 'wx_telugu':
            count = convert_wx_file(
                fpath, lang_name,
                WX_TELUGU_VOWELS, WX_TELUGU_CONSONANTS,
                WX_TELUGU_SPECIAL, HALANT_TELUGU,
                folder
            )
        else:
            continue

        if count:
            results[lang_name] = count
            total += count

    # Summary
    print(f"\n{'='*60}")
    print(f"CONVERSION COMPLETE")
    print(f"{'='*60}")
    print(f"{'Language':<15} {'Words':>10}")
    print(f"{'-'*27}")
    for lang in sorted(results):
        print(f"{lang:<15} {results[lang]:>10,}")
    print(f"{'-'*27}")
    print(f"{'TOTAL':<15} {total:>10,}")


if __name__ == '__main__':
    main()
