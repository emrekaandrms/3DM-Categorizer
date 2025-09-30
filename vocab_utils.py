"""Utility functions for handling vocabulary translation and storage.

Creates/loads a CSV (vocab.csv) with columns:
    en,tr,added_at (ISO date)

translate_tag() uses the free googletrans API to translate English words to Turkish.
If translation fails, returns the original word.
"""
from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Dict

from googletrans import Translator

# Zorunlu kanonik eşleştirmeler (EN -> TR)
HARD_MAP = {
    # figür/simge
    "cross": "hacli",
    "crucifix": "hacli",
    "heart": "kalpli",
    "butterfly": "kelebekli",
    "star": "yildizli",
    "flower": "cicekli",
    "angel": "melekli",
    "saint": "azizli",
    "fish": "balikli",
    "bird": "kuslu",
    "swan": "kugulu",
    "cat": "kedili",
    "dog": "kopekli",
    "lion": "aslanli",
    "elephant": "filli",
    "eagle": "kartalli",
    "spider": "orumcekli",
    "scorpion": "akrepli",
    "panther": "panterli",
    "tiger": "kaplanli",
    "mouse": "fareli",
    "deer": "geyikli",
    "bear": "ayili",
    "key": "anahtarli",
    "lock": "kilitli",
    "evil": "nazarlikli",
    "nazar": "nazarlikli",
    # taş stilleri
    "gem": "tasli",
    "gemstone": "tasli",
    "stone": "tasli",
    "pave": "pave",
    "solitaire": "merkez_tasli",
    # nitelikler
    "engraved": "kazimali",
    "hollow": "icibos",
    "double": "cift",
    "mini": "mini",
    "bold": "kalin",
    "plain": "sade",
    "simple": "sade",
    "basic": "sade",
}

VOCAB_PATH = Path("vocab.csv")
translator = Translator()

def load_vocab() -> Dict[str, str]:
    """Load vocab.csv into dict {en: tr}. Creates empty file if not exists."""
    vocab: Dict[str, str] = {}
    if not VOCAB_PATH.exists():
        VOCAB_PATH.write_text("en,tr,added_at\n", encoding="utf-8")
        return vocab
    with VOCAB_PATH.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            en = row.get("en", "").strip().lower()
            tr = row.get("tr", "").strip().lower()
            if en:
                vocab[en] = tr or en
    return vocab

def append_to_vocab(en: str, tr: str):
    """Append new mapping to csv and in-memory dict."""
    en = en.strip().lower()
    tr = tr.strip().lower() if tr else en
    if not en:
        return
    # load existing lines to check duplicates
    existing = load_vocab()
    if en in existing:
        return
    with VOCAB_PATH.open("a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([en, tr, datetime.now().isoformat(timespec="seconds")])

def translate_tag(en_word: str) -> str:
    """Translate English word to Turkish using googletrans. Fallback to original."""
    en_word = en_word.strip().lower()
    if not en_word:
        return en_word
    vocab = load_vocab()
    if en_word in vocab:
        return vocab[en_word]
    # Kanonik eşleşme
    if en_word in HARD_MAP:
        tr_word = HARD_MAP[en_word]
        append_to_vocab(en_word, tr_word)
        return tr_word
    try:
        res = translator.translate(en_word, src="en", dest="tr")
        tr_word = res.text.lower()
    except Exception:
        tr_word = en_word
    append_to_vocab(en_word, tr_word)
    return tr_word

