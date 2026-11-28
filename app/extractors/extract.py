# -*- coding: utf-8 -*-
"""Girdi dosyalarından ham metni çıkarır: pdf, epub, txt, jpg/png (OCR)."""
import os
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
from ebooklib import epub
import ebooklib
from bs4 import BeautifulSoup


def _satirlari_birlestir(satirlar):
    """Bir PDF bloğunun satırlarını tek paragrafa birleştirir: satır sonu tiresi (keli-/me) küçük harfle devam ediyorsa silinir."""
    par = ""
    for s in satirlar:
        if not par:
            par = s
        elif par.endswith("-") and s[:1].islower():
            par = par[:-1] + s
        else:
            par += " " + s
    return par


def extract_from_pdf(path: str) -> str:
    """Tur PDF (28 Kasım 2026, çıktı denetimi): PDF satırları paragraf olarak birleştirilir. Eskiden her görsel satır ayrı satır
    sayılıyordu; Osmanlıca çıktıda cümleler satır ortasında bölünüyor, tek kelimelik yetim satırlar oluşuyordu. PyMuPDF blokları
    paragraftır; yalnız rakamdan oluşan blok (sayfa numarası) atlanır; sayfa sonunda yarım kalan paragraf (noktalamasız, ardından
    küçük harf) sonraki sayfadakiyle birleşir. OSM_PDF_PARAGRAF=0 eski davranış."""
    doc = fitz.open(path)
    if os.environ.get("OSM_PDF_PARAGRAF", "1") == "0":
        text = [page.get_text() for page in doc]
        doc.close()
        return "\n".join(text)
    paragraflar = []
    for page in doc:
        for b in page.get_text("blocks"):
            if len(b) > 6 and b[6] != 0:
                continue                       # resim bloğu
            satirlar = [s.strip() for s in b[4].split("\n") if s.strip()]
            if not satirlar:
                continue
            par = _satirlari_birlestir(satirlar)
            if par.isdigit() and len(par) <= 4:
                continue                       # sayfa numarası
            if paragraflar and paragraflar[-1][-1:] not in ".!?:;…\"”»)" and par[:1].islower():
                paragraflar[-1] = _satirlari_birlestir([paragraflar[-1], par])
            else:
                paragraflar.append(par)
    doc.close()
    return "\n".join(paragraflar)


def extract_from_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def extract_from_image(path: str, ocr_lang: str = "tur+eng") -> str:
    img = Image.open(path)
    return pytesseract.image_to_string(img, lang=ocr_lang)


def extract_from_epub(path: str) -> str:
    book = epub.read_epub(path)
    parts = []
    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            soup = BeautifulSoup(item.get_content(), "html.parser")
            parts.append(soup.get_text(separator="\n"))
    return "\n".join(parts)


EXTRACTORS = {
    ".pdf": extract_from_pdf,
    ".txt": extract_from_txt,
    ".jpg": extract_from_image,
    ".jpeg": extract_from_image,
    ".png": extract_from_image,
    ".epub": extract_from_epub,
}


def extract_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext not in EXTRACTORS:
        raise ValueError(f"Desteklenmeyen dosya türü: {ext}")
    return EXTRACTORS[ext](path)
