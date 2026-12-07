"""Tur AK (30 Kasım 2026): Latin harfle yazılmış Arapça kalıplar (şehadet, tekbir, besmele, hamdele, selâm, …)
tek parça ve Arapça aslıyla yazılır. Kelime kelime çevrilince "lâ ilâhe" لا الهه، "Allah-û Ekber" الله او اكبر،
"Sübhânellah" سبحانلح oluyordu (30 Kasım denetimi: 90 kitapta 397 yanlış).

Tablo data/arapca_kaliplar.tsv: her satır <düzenli ifade> TAB <Arapça yazım>. İfadeler küçük harfe çevrilmiş ve
şapkası (â î û) korunmuş metinde aranır; Latin harf varyantları (â/a, ü/u, kesme, tire, bitişik yazım) ifadenin
içindedir. Kalıptan sonra gelen Türkçe ek (Allah'ın, illallah'ı, aleyhisselâmın) kurala göre eklenir."""
import os
import re
from pathlib import Path

DOSYA = os.environ.get("ARAPCA_KALIPLAR") or str(Path(__file__).parent.parent / "data" / "arapca_kaliplar.tsv")
_HARF = "a-zçğıöşüâîûāīū"
_KESME = "'’‘ʼʻ"
_SAPKASIZ = str.maketrans("âîûāīū", "aiuaiu")


def _yukle():
    kaliplar = []
    try:
        for satir in open(DOSYA, encoding="utf-8"):
            if not satir.strip() or satir.startswith("#"):
                continue
            p = satir.rstrip("\n").split("\t")
            if len(p) >= 2:
                kaliplar.append((p[0], p[1]))
    except OSError:
        return None
    if not kaliplar:
        return None
    # uzun kalıp önce (şehadetin tamamı "lâ ilâhe illallah"tan, besmelenin tamamı "bismillah"tan önce)
    sirali = sorted(range(len(kaliplar)), key=lambda i: -len(kaliplar[i][0]))
    govde = "|".join(f"(?P<k{i}>{kaliplar[i][0]})" for i in sirali)
    desen = (rf"(?:{govde})"
             rf"(?:(?P<tirnak>[\"\u201d\u00bb]?)(?P<kesme>[{_KESME}])?(?P<ek>[{_HARF}]+))?(?![{_HARF}])")
    return [k[1] for k in kaliplar], re.compile(desen)


_YAZIM, _RE = _yukle() or (None, None)


_EK_KOPULA = re.compile(r"(?:y?[dt][ıiuü]|y?m[ıiuü][şs]|y?s[ae]|[dt][ıiuü]r)(?:m|n|k|r|n[ıiuü]z|l[ae]r|[dt][ıiuü]r)?$")


def ek_gecerli(ek, ek_mi):
    """Kalıptan sonraki ek: genel ek denetimi ya da ek-fiil (aleyhisselâmdı, -mış, -dır, -sa)."""
    if ek.endswith(("ki", "kı")) and len(ek) > 2 and ek_mi(ek[:-2]):
        return True   # aleyhisselâmınki
    return ek_mi(ek) or bool(_EK_KOPULA.match(ek))


def _kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def bul(metin, ek_mi, ek_yaz):
    """[(başlangıç, bitiş, Arapça yazım)] — ek_mi(ek): ek geçerli mi; ek_yaz(son_latin_kelime, ek): ekin yazımı."""
    if not _RE or not metin:
        return []
    kucuk = _kucuk(metin)
    if len(kucuk) != len(metin):
        return []
    sonuc = []
    for m in _RE.finditer(kucuk):
        ad = next(k for k, v in m.groupdict().items() if v is not None and k.startswith("k"))
        yazim = _YAZIM[int(ad[1:])]
        bas, son = m.start(ad), m.end(ad)
        if bas and re.match(rf"[{_HARF}]", kucuk[bas - 1]) and not metin[bas].isupper():
            continue   # başka kelimenin ortası; büyük harfle başlıyorsa bitişik OCR'dır (PeygamberAleyhisselam)
        ek = m.group("ek")
        if ek:
            # Tur AK5: şapkalı ek de ek sayılır ("celle celâlühûnûn" → جلّ جلاله‌نڭ; eskiden kalıp atlanıp kelime kelime çevriliyordu)
            ek = ek.translate(_SAPKASIZ)
            if not ek_gecerli(ek, ek_mi):
                if m.group("kesme") or m.group("tirnak"):
                    sonuc.append((bas, son, yazim))   # kesmeden sonrası ek değil: kalıp yine çevrilir
                continue   # bitişik ve ek değil: başka bir kelimenin parçası (bismillahirrahman… OCR'ı vb.)
            son_kelime = re.split(rf"[\s\-‐{_KESME}]+", metin[bas:son].strip())[-1]
            yazim = yazim + ('"' if m.group("tirnak") else "") + ek_yaz(son_kelime, ek)
            son = m.end("ek")
        sonuc.append((bas, son, yazim))
    return sonuc
