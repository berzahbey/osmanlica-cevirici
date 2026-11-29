"""Tur YZ1 (12 Kasım 2026): çeviriden önce sözlükte bulunamayan kelimeyi sözlükteki biçimine yaklaştırma (yapay zekâsız ön adım).
1) Şapka farkı: metinde şapkasız yazılmış Arapça/Farsça kelime sözlükte şapkalı duruyorsa (tabiydi -> tâbiydi: تابع ایدی).
2) Birleşik kelime: Türkçe ön kelime + sözlükte bulunan kelime (başkahramanları -> baş kahramanları: باش قهرمانلری).
Yalnız kelimenin kendisi (ya da kök + ek) sözlükte HİÇ bulunmuyorsa denenir; bulunan kelimeye dokunulmaz."""
import re
from functools import lru_cache

from . import dictionary
from .alphabet import turkish_lower

_KELIME = re.compile(r"(?<![\w'’‘])([A-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîûāĀ]{4,})(?=['’]|[^\w'’‘]|$)")
_SAPKA = {"a": "â", "i": "î", "u": "û"}
_ON_KELIME = ("baş",)   # yalnız baş + Arapça/Farsça kelime (başkahraman, başmüfettiş); ana+yasa, iç+erik gibi bölme yapılmaz


def _bulunur(wl: str) -> bool:
    return bool(wl in dictionary.HAYRAT_ANAHTAR or dictionary.lookup_exact(wl) or dictionary.lookup_with_suffix(wl)[0])


_ABD_RE = re.compile(r"^abd([üu])(?:l(?!l)([a-zçğıöşüâîû]{2,})|([tdrzsşn])(\3[a-zçğıöşüâîû]{2,}))$")


def _abd_bicim(w: str, wl: str):
    """Tur AB (22 Kasım 2026, İslam Tarihi denetimi): sözlükte olmayan Abd- adı harf-i tarifle ayrılır: Abdülvehhab -> Abdü'l-Vehhab
    (عبد الوهّاب)، Abdurrezzak -> Abdü'r-Rezzak (عبد الرزّاق)، Abduşşems، Abdüsselâm. Önceden fonetik yazılıyordu (آبدولوههاب، عبدوررززاق).
    Önce ü/u değişik biçimi sözlükte aranır (Abdürrahman -> abdurrahman عبد الرحمن); ad kısmı sözlükte tam bulunmalı."""
    m = _ABD_RE.match(wl)
    if not m or dictionary.lookup_exact(wl):
        return None
    diger = wl[:3] + ("u" if m.group(1) == "ü" else "ü") + wl[4:]
    if dictionary.lookup_exact(diger):
        return w[:3] + ("u" if m.group(1) == "ü" else "ü") + w[4:]
    ad = m.group(2) or m.group(4)
    harf = "l" if m.group(2) else m.group(3)
    if not dictionary.lookup_exact(ad):
        return None
    bas = len(w) - len(ad)
    return w[:3] + "ü'" + harf + "-" + w[bas:bas + 1].upper() + w[bas + 1:]


@lru_cache(maxsize=200000)
def _yeni_bicim(w: str):
    wl = turkish_lower(w)
    if wl.startswith("abd"):
        ab = _abd_bicim(w, wl)
        if ab:
            return ab
    if _bulunur(wl) or re.search(r"[çğışöü]", wl) and not re.search(r"[aiu]", wl):
        return None
    # 0) Tur AB2: Hayrat transkripsiyonunda kā = ق, gā = غ (kelime başında 98/98 ve 53/53): kānûn قانون (kânûn كانون "ocak" değil)
    if re.search("[kg]\u0101", wl):
        v = re.sub("(?<=[kg])\u0101", "a", wl).replace("\u0101", "\u00e2")
        h = dictionary.lookup_exact(v) or dictionary.lookup_with_suffix(v)[0]
        if h and re.search("[\u0642\u063a]", str(h[0])):
            return v if w[:1].islower() else v[:1].upper() + v[1:]
    # 1) tek şapka (en fazla ilk 4 a/i/u): tabiydi -> tâbiydi, mahkumu -> mahkûmu
    yerler = [i for i, c in enumerate(wl) if c in _SAPKA][:4]
    for i in yerler:
        v = wl[:i] + _SAPKA[wl[i]] + wl[i + 1:]
        h = dictionary.lookup_exact(v)
        if h and str(h[1]) not in ("tr", "meal") and len(wl) >= 6:     # yalnız kelimenin tamamı (ekli tahmin yanlış köke götürüyor)
            return v if w[:1].islower() else v[:1].upper() + v[1:]
    # 2) birleşik kelime: ön kelime + sözlükte olan (en az 4 harf)
    for on in _ON_KELIME:
        if wl.startswith(on) and len(wl) - len(on) >= 4:
            kalan = wl[len(on):]
            h, ek = dictionary.lookup_with_suffix(kalan)
            kok = kalan[:len(kalan) - len("".join(ek))] if ek else kalan
            hk = dictionary.lookup_exact(kok)
            if hk and len(kok) >= 5 and str(hk[1]) in ("ar", "fa", "ar-fa", "fa-ar") and " " not in hk[0]:
                bas = w[:len(on)]
                return bas + " " + kalan
    return None


_MALAYANI_RE = re.compile(r"\b([Mm])[âa]l[âa]-ya[ʻ‘'’]n[îi]")
_KESME_NORM = str.maketrans({"\u2018": "'", "\u2019": "'", "\u02bb": "'"})


# Tur HL (29 Kasım 2026): "hala" üç kelime: hâlâ حالا (bugünkü yazıda şapkasız), hala "babanın kız kardeşi" خاله (Hayrat: hala
# خاله، halasının خاله‌سنڭ، halam خاله‌م) ve halâ خلا. Ek almış biçim (halalarınız, halanın, halasından) akrabadır: sözlükte kök
# خاله. Eksiz "hala" bugünkü metinde çoğunlukla hâlâ'dır: hâlâ yazılır; yalnız önündeki kelime büyük harfli bir ad (Adeline Hala,
# Ayşe hala) ya da ardından "ve teyze/oğlu/kızı" geliyorsa akrabadır.
_HALA_RE = re.compile(r"(?<![\w'’\-])([Hh])ala(?![\w'’\-])")
_HALA_AKRABA_SONRA = re.compile(r"\s+(?:ve\s+teyze|oğlu|kızı|hanım)", re.I)
_ONCEKI_KELIME = re.compile(r"([^\W\d_]+)(['’][^\W\d_]+)?\s+$")


def _hala(metin: str) -> str:
    def degis(m):
        if _HALA_AKRABA_SONRA.match(metin, m.end()):
            return m.group(0)
        once = _ONCEKI_KELIME.search(metin, max(0, m.start() - 60), m.start())
        if once and once.end() == m.start() and once.group(1)[:1].isupper():
            onu = metin[:once.start()].rstrip()
            cumle_basi = not onu or onu[-1] in ".!?:;\"“”'’—–-\n("
            from .alphabet import turkish_lower
            if not (cumle_basi and dictionary.lookup_exact(turkish_lower(once.group(1)))):
                return m.group(0)        # Adeline Hala, Fatma hala: ad + hala (akraba)
        return m.group(1) + "âlâ"
    return _HALA_RE.sub(degis, metin)


# Tur KB (29 Kasım 2026): kesmesiz "Batının" iki kelime olabilir: Batı'nın (yön, باتینڭ) ve bâtının (باطنڭ). Cümlede doğu geçiyorsa
# ya da büyük harfle yazılıp cümlede zâhir geçmiyorsa yöndür: "Doğunun ve Batının şehirleri", "Batının tecessüsü".
# "batın" tek başına (eksiz, şapkasız) bâtın'dır (sözlük: باطن); "Batının da zahirin…" bâtın kalır.
_BATININ_RE = re.compile(r"(?<![\w'’\-])([Bb])atının(?![\w'’\-])")
_DOGU_RE = re.compile(r"(?<![\w])[Dd]o[ğg]u(?:nun|ya|da|dan|lu|lular|nun)?(?![\w])|\b[Gg]arb|\bAvrupa")
_ZAHIR_RE = re.compile(r"(?i)z[aâ]hir")


def _batinin(metin: str) -> str:
    def degis(m):
        bas = max(metin.rfind(".", 0, m.start()), metin.rfind("\n", 0, m.start())) + 1
        son = len(metin)
        for c in ".\n":
            i = metin.find(c, m.end())
            if i != -1:
                son = min(son, i)
        cumle = metin[bas:son]
        if _DOGU_RE.search(cumle) or (m.group(1) == "B" and not _ZAHIR_RE.search(cumle)):
            return m.group(1) + "atı'nın"
        return m.group(0)
    return _BATININ_RE.sub(degis, metin)


def duzelt_metin(metin: str) -> str:
    if not isinstance(metin, str):
        return metin
    if "atının" in metin:
        metin = _batinin(metin)
    if "ala" in metin and ("hala" in metin or "Hala" in metin):
        metin = _hala(metin)
    if "l" in metin and "-ya" in metin:
        metin = _MALAYANI_RE.sub(lambda m: m.group(1) + "âlâya'nî", metin)   # Tur AB2: mâlâ-ya'nî مالایعنی (Hayrat)
    if "seb" in metin.lower():
        metin = re.sub(r"\b([Ss]eb)[ʻ‘’](a)", r"\1'\2", metin)                  # seb‘a / sebʻa -> seb'a (sözlük anahtarı)
    return _KELIME.sub(lambda m: _yeni_bicim(m.group(1)) or m.group(1), metin)
