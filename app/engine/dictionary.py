# -*- coding: utf-8 -*-
"""
Osmanlica kelime sozlugu.

NOT: Kanar sozlugunden (referans/kontrol amacli) cikarilan ~10.000 kelime
ile buyutulmustur. Ayrica ekli kelimeler (orn. "rabbi" = "rab" + "-i") icin
basit bir ek ayirma (suffix stripping) katmani eklenmistir.

TSV format: latin_kelime<TAB>osmanlica_yazim<TAB>koken(ar/fa/tr/other)
"""
import csv
import re
from pathlib import Path
from .alphabet import turkish_lower

DATA_FILE = Path(__file__).parent.parent / "data" / "ottoman_dict.tsv"
# Türkçe kelime düzeltmeleri: sözlükten sonra okunur (sözlük kaydı Türkçe kelimeyle çakışınca Türkçe kazanır)
DUZELTME_FILE = Path(__file__).parent.parent / "data" / "duzeltmeler.tsv"
HAYRAT_DUZELT_FILE = Path(__file__).parent.parent / "data" / "hayrat_duzelt.tsv"
KITAP_SOZLUK_FILE = Path(__file__).parent.parent / "data" / "kitap_sozlugu.tsv"  # Tur R: kitaplardan, Claude'un okuyarak secti (Hayrat ezer)
MEAL_FILE = Path(__file__).parent.parent / "data" / "hayrat_meal.tsv"  # Tur KM5: Hayrat Osmanlıca Kur'an mealiyle doğrulanan kelimeler (Hayrat ezer)
HAYRAT_FILE = Path(__import__("os").environ.get("HAYRAT_DOSYA") or Path(__file__).parent.parent / "data" / "hayrat.tsv")  # Risale-i Nur (Hayrat) eksik kelimeler
HAYRAT_AZ_FILE = Path(__file__).parent.parent / "data" / "hayrat_az.tsv"  # Hayrat'ta az geçen, meallerde gereken kelimeler
# Tur L: Hayrat'ta 1 kez geçen ya da sözlüğe girmemiş kelimeler; yalnız hiçbir sözlükte olmayan anahtar için (OSM_HAYRAT_TEK=0 kapatır)
HAYRAT_TEK_FILE = Path(__file__).parent.parent / "data" / "hayrat_tek.tsv"

SEED_DICTIONARY = {
    "kitap": ("كتاب", "ar"), "kalem": ("قلم", "ar"), "insan": ("انسان", "ar"),
    "kalp": ("قلب", "ar"), "ilim": ("علم", "ar"), "dünya": ("دنيا", "ar"),
    "hayat": ("حيات", "ar"), "ruh": ("روح", "ar"), "nur": ("نور", "ar"),
    "aşk": ("عشق", "ar"), "zaman": ("زمان", "fa"), "mektup": ("مكتوب", "ar"),
    "kelam": ("كلام", "ar"), "kelime": ("كلمه", "ar"), "devlet": ("دولت", "ar"),
    "millet": ("ملت", "ar"), "hukuk": ("حقوق", "ar"), "adalet": ("عدالت", "ar"),
    "cumhuriyet": ("جمهوريت", "ar"), "vatan": ("وطن", "ar"), "hürriyet": ("حريت", "ar"),
    "medeniyet": ("مدنيت", "ar"), "tarih": ("تاريخ", "ar"), "mektep": ("مكتب", "ar"),
    "muallim": ("معلم", "ar"), "kütüphane": ("كتابخانه", "ar-fa"), "sabah": ("صباح", "ar"),
    "akşam": ("اقشام", "tr"), "selam": ("سلام", "ar"), "merhaba": ("مرحبا", "ar"),
    "dost": ("دوست", "fa"), "düşman": ("دشمن", "fa"), "padişah": ("پادشاه", "fa"),
    "şehir": ("شهر", "fa"), "hane": ("خانه", "fa"), "name": ("نامه", "fa"),
    "gül": ("گل", "fa"), "bahar": ("بهار", "fa"), "yıldız": ("ییلدز", "tr"),
    "güneş": ("گونش", "tr"), "ay": ("آی", "tr"), "su": ("صو", "tr"),
    "ateş": ("آتش", "fa"), "toprak": ("طوپراق", "tr"), "hava": ("هوا", "ar"),
    "âlem": ("عالم", "ar"), "kâinat": ("كائنات", "ar"), "hakikat": ("حقيقت", "ar"),
    "hikaye": ("حكايه", "ar"), "kıssa": ("قصه", "ar"), "rüya": ("رويا", "ar"),
    "sevgi": ("سوگی", "tr"), "sevgili": ("سوگیلی", "tr"), "gönül": ("گونل", "tr"),
    "can": ("جان", "fa"), "cihan": ("جهان", "fa"), "yar": ("یار", "fa"),
    "derya": ("دریا", "fa"), "deniz": ("دكز", "tr"), "dağ": ("طاغ", "tr"),
    "taş": ("طاش", "tr"), "ağaç": ("آغاج", "tr"), "çiçek": ("چیچك", "tr"),
    "kuş": ("قوش", "tr"), "ev": ("اى", "tr"), "kapı": ("قاپو", "tr"),
    "yol": ("یول", "tr"), "gece": ("گیجه", "tr"), "gündüz": ("گوندوز", "tr"),
    "sene": ("سنه", "ar"), "yıl": ("ییل", "tr"), "ay(takvim)": ("ماه", "fa"),
    "kadın": ("قادین", "tr"), "erkek": ("ایركك", "tr"), "çocuk": ("چوجق", "tr"),
    "anne": ("آنه", "tr"), "baba": ("بابا", "fa"), "kardeş": ("قرنداش", "tr"),
    "arkadaş": ("آرقاداش", "tr"), "hoca": ("خواجه", "fa"), "efendi": ("افندی", "tr"),
    "bey": ("بك", "tr"), "paşa": ("پاشا", "tr"), "sultan": ("سلطان", "ar"),
    "şeyh": ("شیخ", "ar"), "derviş": ("درویش", "fa"), "âşık": ("عاشق", "ar"),
    "maşuk": ("معشوق", "ar"), "hasret": ("حسرت", "ar"), "hüzün": ("حزن", "ar"),
    "sevinç": ("سوینج", "tr"), "keder": ("كدر", "ar"), "gam": ("غم", "fa"),
    "elem": ("الم", "ar"), "vuslat": ("وصال", "ar"), "firkat": ("فرقت", "ar"),
    "beka": ("بقا", "ar"), "fena": ("فنا", "ar"), "ezel": ("ازل", "ar"),
    "ebed": ("ابد", "ar"), "kader": ("قدر", "ar"), "nasip": ("نصیب", "ar"),
    "rızık": ("رزق", "ar"), "şükür": ("شكر", "ar"), "sabır": ("صبر", "ar"),
}

# Sondan denenecek ekler, UZUNDAN KISAYA siralanmis olmali
SUFFIXES = [
    "ler", "lar",
    "lerinden", "larından", "lerinin", "larının", "lerine", "larına",
    "lerini", "larını", "lerde", "larda", "lerden", "lardan",
    "leri", "ları", "nden", "ndan",
    "nin", "nın", "nun", "nün",
    "sin", "sın", "sun", "sün",
    "dirler", "dırlar", "durlar", "dürler",
    "tirler", "tırlar", "turlar", "türler",
    "dir", "dır", "dur", "dür", "tir", "tır", "tur", "tür",
    "den", "dan", "ten", "tan", "de", "da", "te", "ta",
    "ye", "ya", "yi", "yı", "yu", "yü",
    "si", "sı", "su", "sü",
    "im", "ım", "um", "üm",
    "in", "ın", "un", "ün",
    "i", "ı", "u", "ü", "e", "a",
]


# Sadece sözlük aramasında kullanılan ek ekler: -la/-le (ile), yapım ekleri -lık/-lı ve birleşimleri
EXTRA_LOOKUP_SUFFIXES = ("la le yla yle lık lik luk lük lı li lu lü lığı liği luğu lüğü "
                         "lığını liğini luğunu lüğünü lığa liğe luğa lüğe cı ci cu cü çı çi çu çü sız siz suz süz sızlık sizlik suzluk süzlük sızlığı sizliği").split()
LOOKUP_SUFFIXES = SUFFIXES + [x for x in EXTRA_LOOKUP_SUFFIXES if x not in SUFFIXES]
LOOKUP_SUFFIXES += [x for x in ("sel", "sal") if x not in LOOKUP_SUFFIXES]   # tarihsel تاریخسل

HAYRAT_ANAHTAR = set()   # Hayrat'tan gelen tam kelimeler: sonradan ek kurallarıyla değiştirilmez (tek ölçü)

# Hayrat'ta kesme işaretinden sonra ayrı kalmış ek parçaları (Allah'ın -> "ın" ڭ, ...'tan -> "tan" دن) kelime sayılmaz:
# anahtar bir ek ve yazımın ilk harfi kelimenin ilk sesine uymuyor (in -> ڭ, ün -> ڭ, tan -> دن). Yoksa inin -> ڭین, ünlü -> ڭلو.
_BAS_HARF = {"b": "ب", "c": "ج", "ç": "چج", "d": "دطض", "f": "ف", "g": "كغگ", "h": "حهخ", "j": "ژ", "k": "كقغ", "l": "ل",
             "m": "م", "n": "ن", "p": "پب", "r": "ر", "s": "سصث", "ş": "ش", "t": "تط", "v": "و", "y": "ی", "z": "زذضظ"}
_EK_ANAHTAR = set(LOOKUP_SUFFIXES) | {"daki", "deki", "taki", "teki"}


def _hayrat_ek_parcasi(latin: str, osm: str) -> bool:
    if len(latin) < 2 or latin not in _EK_ANAHTAR or not osm:   # tek harf (i/ı -> ی) kalır: İbn-î Sinâ ابن ی سینا
        return False
    c = latin[0]
    if c in "aeıioöuüâîû":
        return osm[0] not in "اآأعئ"
    return osm[0] not in _BAS_HARF.get(c, osm[0])



# Tur A (13 Ekim): ottoman_dict'in şapkası düşmüş ("sozlukler") kayıtlarından, çekimli Türkçe/Arapça biçimle çakışıp onu gölgeleyenler
# (katın قاطن = kat+ın، uyun عیون = uy+un، hamda حمضه = hamd+a، kısar قصار = kıs+ar). Bu kayıtlar ottoman_dict'ten okunmaz; kelime kök + ek olarak çözülür.
CIKAR_FILE = Path(__file__).parent.parent / "data" / "sozluk_cikar.txt"
_CIKAR = set()
if CIKAR_FILE.exists():
    _CIKAR = {x.strip() for x in open(CIKAR_FILE, encoding="utf-8") if x.strip() and not x.startswith("#")}


def _load_extra_from_tsv() -> dict:
    extra = {}
    for dosya in (DATA_FILE, DUZELTME_FILE, KITAP_SOZLUK_FILE, MEAL_FILE, HAYRAT_FILE, HAYRAT_AZ_FILE):  # Hayrat en son: tek ölçü
        if not dosya.exists():
            continue
        with open(dosya, "r", encoding="utf-8") as f:
            reader = csv.reader(f, delimiter="\t")
            for row in reader:
                if len(row) >= 3 and not row[0].startswith("#") and row[1].strip():
                    latin, osmanli, origin = row[0].strip(), row[1].strip(), row[2].strip()
                    if dosya == DATA_FILE and turkish_lower(latin) in _CIKAR:
                        continue
                    if not any("\u0621" <= c <= "\u064a" or "\u066e" <= c <= "\u06d3" or "\u06fa" <= c <= "\u06ff" for c in osmanli):
                        continue                      # harfsiz kayıt (Hayrat: as -> ؑ، asm -> ؐ): yalnız işaret, kelime değil
                    # Tur E: sözlüklerden gelen çok yazımlı kayıt ("گراهت ، گراهیت", "انهار - انهر", "رسوا - ی"): ilk yazım;
                    # tek kelimelik anahtarda tekrarlanan değer ("yavaş" -> یاواش یاواش, Hayrat'taki ikilemeden): tek kelime
                    if "،" in osmanli or " - " in osmanli:
                        osmanli = re.split(r"\s*،\s*|\s+-\s+", osmanli)[0].strip() or osmanli
                    _parca = osmanli.split()
                    if " " not in latin and len(_parca) > 1 and len(set(_parca)) == 1:
                        osmanli = _parca[0]
                    if osmanli[:1] in "إأ":
                        osmanli = "ا" + osmanli[1:]   # Osmanlıcada kelime başında hemze yazılmaz (إنعام -> انعام)
                    if osmanli.endswith("اء") and " " not in osmanli and not re.search("[âa]en$", latin.lower()):   # Tur L: iktifâen اكتفاء (tenvin hemzede)
                        osmanli = osmanli[:-1]        # sondaki hemze yazılmaz: شفاء -> شفا، كبریاء -> كبریا (Risale)
                    if osmanli.endswith("ة"):
                        _son = latin.rstrip("'")[-1:].lower()
                        if _son in ("t", "d"):
                            osmanli = osmanli[:-1] + "ت"                 # ماهیة -> ماهیت
                        elif _son in ("e", "a", "â"):
                            osmanli = osmanli[:-1] + "ه"                 # -e ile biten: ه
                    if dosya in (HAYRAT_FILE, HAYRAT_AZ_FILE) and _hayrat_ek_parcasi(turkish_lower(latin), osmanli):
                        continue                      # Hayrat'ta kesmeden sonra kalmış ek parçası (in -> ڭ): kelime değil
                    extra[turkish_lower(latin)] = (osmanli, origin)
                    if dosya in (HAYRAT_FILE, HAYRAT_AZ_FILE):
                        HAYRAT_ANAHTAR.add(turkish_lower(latin))
    # Tur AB2 (22 Kasım 2026): Hayrat'ın kendi kaynakları arasında çelişen ve dil bilgisine aykırı kayıt (sıfatına صفته = "sıfata";
    # Hayrat sınavında aynı kelime صفتنه). Bu dosya Hayrat'tan SONRA okunur; yalnız doğrulanmış kayıt girer.
    if HAYRAT_DUZELT_FILE.exists():
        for row in csv.reader(open(HAYRAT_DUZELT_FILE, encoding="utf-8"), delimiter="\t"):
            if len(row) >= 3 and not row[0].startswith("#") and row[1].strip():
                extra[turkish_lower(row[0].strip())] = (row[1].strip(), row[2].strip())
    return extra


def load_dictionary() -> dict:
    combined = dict(SEED_DICTIONARY)
    combined.update(_load_extra_from_tsv())
    return combined


DICTIONARY = load_dictionary()

# Osmanlıca yazımda tutarlılık: Arapça ye (ي) yerine Osmanlıca/Farsça ye (ی), Farsça kef (ک) yerine kef (ك)
DICTIONARY = {k: (v[0].replace("\u064a", "\u06cc").replace("\u06a9", "\u0643").replace("\u0656", ""), v[1]) for k, v in DICTIONARY.items()}   # Tur P: alt elif (ٖ) artığı silinir

# ---------------- Şedde (ّ) ----------------
# Arapça/Farsça kökenli kelimelerde ikizleşen harfin üzerine şedde konur: muallim -> معلّم, cennet -> جنّت.
# İkizleşme Latin yazımdaki çift harften anlaşılır. Harfin karşılığı belirsizse şedde konmaz.
# Türkçe kelimelerde şedde kullanılmaz. Hayrat'tan gelen kelimeye otomatik şedde konmaz (şeddesi Hayrat'taki gibi:
# rahmettir رحمتدر). Kapatmak için: OSM_SEDDE=0
import os as _os
_SEDDE = "\u0651"
_HARF_KARSILIK = {"b": "ب", "c": "ج", "ç": "چ", "d": "دض", "f": "ف", "g": "غگ", "h": "حهخ", "j": "ژ",
                  "k": "كق", "l": "ل", "m": "م", "n": "ن", "p": "پ", "r": "ر", "s": "سصث", "ş": "ش",
                  "t": "تط", "v": "و", "y": "ی", "z": "زذضظ"}
_SEDDE_KOKEN = {"ar", "ar-fa", "fa-ar", "sozlukler"}
_TURKCE_CIFT = {"elli", "anne", "yassı", "belli", "bellik", "bellek", "belli", "ille", "dokkuz"}


def _sedde_koy(latin: str, osm: str) -> str:
    if _SEDDE in osm or " " in osm.strip():  # iki kelimelik kayıtlar (emretti -> امر ایتدی): Türkçe kısma şedde konmaz
        return osm
    for i in range(len(latin) - 1):
        ch = latin[i]
        if ch != latin[i + 1] or ch not in _HARF_KARSILIK or (i > 0 and latin[i - 1] == ch):
            continue
        adaylar = _HARF_KARSILIK[ch]
        # Latin'de bu ünsüzün kaç "grubu" var (çift harf tek grup sayılır) ve bizimki kaçıncı?
        gruplar, sira, j = 0, None, 0
        while j < len(latin):
            if latin[j] == ch:
                if j == i:
                    sira = gruplar
                gruplar += 1
                while j + 1 < len(latin) and latin[j + 1] == ch:
                    j += 1
            j += 1
        konumlar = [k for k, c in enumerate(osm) if c in adaylar]
        if sira is None or len(konumlar) != gruplar:
            continue  # belirsiz: şedde koyma
        k = konumlar[sira]
        osm = osm[:k + 1] + _SEDDE + osm[k + 1:]
    return osm


if _os.environ.get("OSM_SEDDE", "1") != "0":
    DICTIONARY = {k: ((_sedde_koy(k, v[0]), v[1]) if (v[1] in _SEDDE_KOKEN and k not in _TURKCE_CIFT and k not in HAYRAT_ANAHTAR
                                                      and any(k[i] == k[i + 1] and k[i] in _HARF_KARSILIK
                                                              for i in range(len(k) - 1))) else v)
                  for k, v in DICTIONARY.items()}


def _flat(s: str) -> str:
    """Şapkaları kaldırır: âhiret -> ahiret, îman -> iman, ûlâ -> ula."""
    return s.replace("â", "a").replace("î", "i").replace("û", "u")


# Şapkası farklı olunca anlamı değişen, günlük Türkçede şapkasız yazılan kelimeler:
# bunlarda şapkasız eşleştirme YAPILMAZ (kar≠kâr, hala≠hâlâ ...).
_FLAT_EXCLUDE = {"hala", "kar", "ama", "yar", "hal", "alem", "adet", "asik", "aşık", "dahi",
                 "rahim", "alim", "katil", "hakim", "sura", "şura", "yarim", "yaran"}

# Sözlükte şapkalı kayıtlı kelimeler için şapkasız ek anahtarlar (âhiret -> ahiret).
# Tur G: şapkasız tenvinli kayıt (hakikaten حقیقةً) Hayrat'taki şapkalı yazımı alır (hakîkaten حقیقتًا)
_HAYRAT_DUZ = {}
for _k in HAYRAT_ANAHTAR:
    if _k in DICTIONARY:
        _HAYRAT_DUZ.setdefault(_flat(_k), _k)
for _k, _v in list(DICTIONARY.items()):
    if _v[0].endswith("\u0629\u064b") and _k not in HAYRAT_ANAHTAR and _HAYRAT_DUZ.get(_k) and _HAYRAT_DUZ[_k] != _k \
            and DICTIONARY[_HAYRAT_DUZ[_k]][0].endswith("\u0627"):
        DICTIONARY[_k] = DICTIONARY[_HAYRAT_DUZ[_k]]

# Tur L: Hayrat'ta 1 kez geçen / sözlüğe girmemiş kelimeler ayrı tutulur: yalnız kelimenin TAMAMI eşleşince kullanılır,
# kök olarak (ek ayırmada, türetmede) kullanılmaz (aşır عشر kaydı aşırı'yı bozmasın). Hayrat kelimesi gibi korunur.
import unicodedata as _unicodedata_tek
HAYRAT_TEK = {}
if HAYRAT_TEK_FILE.exists() and _os.environ.get("OSM_HAYRAT_TEK", "1") != "0":
    with open(HAYRAT_TEK_FILE, "r", encoding="utf-8") as _f:
        for _row in csv.reader(_f, delimiter="\t"):
            if len(_row) >= 3 and not _row[0].startswith("#") and _row[1].strip():
                _a = turkish_lower(_row[0].strip())
                # Tur M: metin uzun ünlü işaretini (ā ī ū) şapkaya çevirir (kādir -> kâdir): anahtar da çevrilir
                _a = _unicodedata_tek.normalize("NFC", _a).translate(str.maketrans({"\u0101": "\u00e2", "\u012b": "\u00ee", "\u016b": "\u00fb"}))
                if _a not in DICTIONARY:
                    HAYRAT_TEK[_a] = _row[1].strip().replace("\u064a", "\u06cc").replace("\u06a9", "\u0643")
                    HAYRAT_ANAHTAR.add(_a)

FLAT = {}
for _k, _v in DICTIONARY.items():
    _fk = _flat(_k)
    if _fk != _k and len(_fk) >= 4 and _fk not in DICTIONARY and _fk not in _FLAT_EXCLUDE and _fk not in _CIKAR:
        FLAT.setdefault(_fk, _v)

# Tur P: kesmesiz/ayınsız yazım (mukatta'ât -> mukattaat, ta'mîrât -> tamirat). Yalnız sözlükte yoksa;
# Türkçe kök (Zemberek) ya da Türkçe kök + ek olan yazım alınmaz (tan, kas, tersi). OSM_KESMESIZ=0 kapatır.
_KESME_SIL = {ord(_c): None for _c in "'\u2019\u2018\u02bf\u02be`"}
if _os.environ.get("OSM_KESMESIZ", "1") != "0":
    _ZK = set()
    _zf = Path(__file__).parent.parent / "data" / "zemberek_kok.txt"
    if _zf.exists():
        _ZK = {_l.split()[0].lower() for _l in open(_zf, encoding="utf-8") if _l.strip()}

    def _turkce_mi(w):
        if w in _ZK:
            return True
        return any(w.endswith(_e) and len(w) - len(_e) >= 3 and w[: -len(_e)] in _ZK for _e in LOOKUP_SUFFIXES)
    _EK_KESME = set(LOOKUP_SUFFIXES) | _EK_ANAHTAR | set("yi yı yu yü ye ya nın nin nun nün ın in un ün e a i ı u ü ndan nden".split())

    def _ek_ayiraci(k):
        # kesme ek ayıracıysa (türkçe'yi, feyzi'nin) kesmesiz yazım üretilmez: yalnız ayın/hemze kesmesi
        return any(_c in k and k.rsplit(_c, 1)[1] in _EK_KESME for _c in "'\u2019")
    _say = {}
    for _k, _v in DICTIONARY.items():
        _fk = _flat(_k).translate(_KESME_SIL)
        if _fk != _flat(_k) and len(_fk) >= 4:
            _say.setdefault(_fk, set()).add(_v[0])
    for _k, _v in DICTIONARY.items():
        _fk = _flat(_k).translate(_KESME_SIL)
        if (_fk != _flat(_k) and len(_fk) >= (7 if _v[1] == "sozlukler" else 5) and len(_say[_fk]) == 1 and _fk not in DICTIONARY and _fk not in FLAT
                and _fk not in _FLAT_EXCLUDE and _fk not in _CIKAR and not _turkce_mi(_fk) and not _ek_ayiraci(_k)
                and _fk.replace("yy", "y") not in DICTIONARY):   # çift y: Hayrat'ın tek y'li yazımı (cemiyet جمعیت, Tur N)
            FLAT[_fk] = _v


def _get(key: str):
    """Tam eşleşme; yoksa şapkasız eşleşme (ahiret -> âhiret, ya da tersi)."""
    return DICTIONARY.get(key) or FLAT.get(key) or (None if key in _CIKAR else DICTIONARY.get(_flat(key)))


_SERTLES = {"ğ": "k", "b": "p", "c": "ç"}
_YUMUSAMA_KOKEN = {"ar", "fa", "ar-fa", "fa-ar"}


def _get_soft(stem: str):
    """Kök sözlükte yoksa, ek önünde yumuşamış son ünsüzü geri sertleştirip dener: mantığ -> mantık.
    Sadece Arapça/Farsça kökenli kelimelerde: Osmanlıcada onlarda yumuşama yazıya yansımaz (منطقی),
    Türkçe kelimelerde ise yansır (çocuğu -> چوجوغی), o yüzden Türkçe kelimelere uygulanmaz."""
    hit = _get(stem)
    if hit or len(stem) < 3 or stem[-1] not in _SERTLES:
        return hit
    alt = _get(stem[:-1] + _SERTLES[stem[-1]])
    return alt if alt and alt[1] in _YUMUSAMA_KOKEN else None


_T_EKLER_SES = set("tir tır tur tür ten tan te ta tirler tırlar turlar türler".split())


def _ek_ses_uygun(stem: str, suf: str) -> bool:
    """t'li ekler sadece sert ünsüzden (ç f h k p s ş t) sonra gelir."""
    return not (suf in _T_EKLER_SES and stem[-1:] not in "çfhkpsşt")


def lookup_exact(word: str):
    """Ek ayırmadan, sadece kelimenin kendisini arar."""
    return _get(turkish_lower(word).strip())


def _lookup_with_suffix_stripping(word: str):
    """Dogrudan bulunamayan kelime icin, yaygin Turkce eklerini sondan
    tek tek deneyerek kok halini sozlukte arar. (kok_hit, ek) dondurur -
    ek bilgisi kaybolmasin diye ayri dondurulur, cagiran taraf ekin
    Osmanlica karsiligini kendisi ekler."""
    for suf in LOOKUP_SUFFIXES:
        if word.endswith(suf):
            stem = word[: -len(suf)]
            if len(stem) < 2:
                continue
            hit = _get(stem)
            if hit:
                return hit, suf
    return None, None


def lookup(word: str):
    """Verilen Latin harfli Turkce kelimeyi sozlukte arar. Once tam
    eslesmeyi dener, bulamazsa ek ayirma ile kok halini dener.
    UYARI: ek bilgisini atar - suffix'i de istiyorsan lookup_with_suffix
    kullan."""
    w = turkish_lower(word).strip()
    hit = _get(w)
    if hit:
        return hit
    hit, _ = _lookup_with_suffix_stripping(w)
    return hit


def _ilgi_koku_mu(kok, h, ekler):
    """İlgi hâlindeki biçim (vahdetin -> وحدتڭ) kök sayılmaz: ilgi ekinden sonra hâl eki gelmez (yalnız -ki)."""
    if not (h and ekler and len(kok) > 3):
        return False
    if h[0].endswith("\u06ad") and kok.endswith(("in", "ın", "un", "ün")) and not ekler[0].startswith("ki"):
        return True
    return _iyelik_kok_mu(kok, h, ekler)


def _iyelik_kok_mu(kok, h, ekler):
    """İyelik hâlindeki biçim (cevabı جوابی، dili دیلی، kolu قولی) + n'li/m'li ek kök sayılmaz: cevab + ının -> جوابنڭ، dil + imiz -> دیلمز،
    kol + una -> قولنه (Hayrat). Kısa kök sözlükte olmalı (Türkçe Hayrat kökü yumuşamasıyla: varlığ- -> varlık). Çoğul + iyelik (-ları) kalır."""
    return bool(h and ekler) and h[0].endswith("\u06cc") and kok[-1:] in "ıiuü" and kok[-2:-1] not in "aeıioöuüâîû" \
        and ekler[0][:1] in ("n", "m") and not kok[:-1].endswith(("lar", "ler")) \
        and bool(_get_soft(kok[:-1]) or _derin_kok_hit(kok[:-1]))


_ZKOK = None
_SERT_SON = {"b": "p", "c": "ç", "d": "t", "ğ": "k", "g": "k"}


def _zkok():
    global _ZKOK
    if _ZKOK is None:
        yol = Path(__file__).parent.parent / "data" / "zemberek_kok.txt"
        _ZKOK = set(open(yol, encoding="utf-8").read().split()) if yol.exists() else set()
    return _ZKOK


def _ek_sirasi_gecerli(sufs) -> bool:
    from .rules import ek_sirasi_gecerli
    return ek_sirasi_gecerli(sufs)


def _ek_zinciri_mi(s: str, derin: int = 3) -> bool:
    """s boş ya da en çok `derin` ekten oluşuyor mu (LOOKUP_SUFFIXES)."""
    if not s:
        return True
    if derin == 0:
        return False
    return any(s.endswith(e) and _ek_zinciri_mi(s[: -len(e)], derin - 1) for e in LOOKUP_SUFFIXES)


def _zemberek_uzun_kok(w: str, sufs) -> bool:
    """Tur ZK (28 Kasım 2026, çıktı denetimi): sözlükte bulunan kısa kök + dil bilgisine aykırı ek dizisi (yönelme + ilgi: pu+a+nın)
    yerine kelimenin başı sözlükte olmayan daha uzun bir Türkçe köke (Zemberek) ve kalanı eklere ayrılabiliyorsa sözlük yolu kullanılmaz
    (kural motoru o kökü yazar); ek dizisi geçerliyse (bil+im+in) dokunulmaz:
    puanın = puan+ın (sözlükteki "pu" + a + nın değil: پوه‌نڭ)، düzenini = düzen+i+ni (düz + e + nin + i değil).
    Uzun kök sözlükte de varsa bu kurala gerek yok (sözlük yolu zaten onu bulur). OSM_TUR_ZK=0 kapatır."""
    if _os.environ.get("OSM_TUR_ZK", "1") == "0":
        return False
    z = _zkok()
    if sufs and sufs[-1] in ("sel", "sal"):
        return False                       # -sel/-sal türetmesi sözlük kökünün harfleriyle (cinsel جنسل، tarihsel)
    from . import kok as _kok
    kisa = len(w) - len("".join(sufs))
    for n in range(len(w), kisa + 1, -1):
        r = w[:n]
        if "V" in _kok.KOK.get(r, {}) or w[n:n + 2] in ("ik", "ık", "uk", "ük", "iş", "ış", "uş", "üş") \
                or (r[-2:] in ("ik", "ık", "uk", "ük", "iş", "ış", "uş", "üş") and r[:-2] in z):
            continue                       # fiil kökü (yönel-ik): sözlük yolu eskisi gibi (yönelik یوڭلیك)
        if len(r) >= 4 and r in z and not _get(r) and _ek_zinciri_mi(w[n:]):
            return True
    return False


def _iyelik_kisa(kok, h, ekler):
    """Yanlış kök turu (13 Ekim): sözlükteki iyelik biçimi (oğlu اوغلی، kolu قولی، boynu بوینی) + n'li/m'li ek. Kısa kök sözlükte yoksa
    (kol, oğl, boyn) ama Zemberek'e göre gerçek kökse (kol; ünlü düşmesiyle oğul, boyun; yumuşamayla kitab -> kitap) ve iyelik biçiminin
    kendisi kök değilse, kısa kökün yazımı iyelik biçiminin yazımından ی atılarak alınır, ekler sözlük yolundan yazılır:
    oğl + u+nu -> اوغلنی، kol + u+na -> قولنه، boyn + u+na -> بویننه (Hayrat). (kısa_hit, [ünlü] + ekler) ya da None. OSM_YANLIS_KOK=0 kapatır."""
    if _os.environ.get("OSM_YANLIS_KOK", "1") == "0":
        return None
    if not (h and ekler and len(kok) >= 4) or not h[0].endswith("\u06cc") or len(h[0]) < 3:
        return None
    v, r = kok[-1], kok[:-1]
    if v not in "ıiuü" or r[-1:] in "aeıioöuüâîû" or ekler[0][:1] not in ("n", "m") or r.endswith(("lar", "ler")):
        return None
    z = _zkok()
    if not z or kok in z:
        return None                        # iyelik biçimi gibi görünen gerçek kök (kapı، yazı، dolu) bölünmez
    gercek = r in z or (r[:-1] + _SERT_SON.get(r[-1], r[-1])) in z \
        or (len(r) >= 3 and r[-2] not in "aeıioöuüâîû" and (r[:-1] + v + r[-1]) in z)   # oğl -> oğul، boyn -> boyun
    if not gercek:
        return None
    # Kökün yazımı (v3): iyelik biçiminin kendi yazımından (Hayrat: tahlili تحلیلی -> تحلیل، batını باطنی -> باطن; sözlükteki tahlil تخلیل،
    # batın بطن eşsesli başka kelime). Türkçe kelimede sözlük kökü yalnız ünlü harfiyle ayrılıyorsa sözlük kökü (bütün بتون; Hayrat'ın
    # bütünü بوتونی azınlık). Arapça/Farsça kelimede -i nisbet -î olabilir (sofi صوفی، Gazali): sözlükte geçerli kök yoksa dokunulmaz.
    kok_hit = _get_soft(r) or _derin_kok_hit(r)
    if kok_hit and (" " in kok_hit[0] or "\u060c" in kok_hit[0]):
        kok_hit = None                     # anlam karşılığı kaydı (gazal غزال ، غزاله): kök değil
    kisa = h[0][:-1]
    _sesli = lambda x: re.sub("[\u0627\u0648\u06cc\u0651]", "", x)
    if kok_hit and h[1] == "tr" and kok_hit[1] == "tr" and _sesli(kok_hit[0]) == _sesli(kisa):
        kisa = kok_hit[0]
    elif not kok_hit and h[1] != "tr" and v == "i":
        return None
    if kisa[-1:] in ("\u0648", "\u0627", "\u06cc", "\u0647"):
        return None                        # kökün son harfi ünlü harfi: belirsiz, dokunulmaz
    if r[-1] == "t" and kisa.endswith("\u062f"):
        return None                        # tokatı طوقادی: Hayrat'ta kök hem طوقات hem طوقاد; kök yazımı belirsiz
    from . import rules  # döngüsel içe aktarma olmasın diye burada
    ekler = list(ekler)
    yeni = [v + ekler[0]] + ekler[1:] if (v + ekler[0]) in _ISIM_EKLERI else [v] + ekler   # u + nu -> unu، i + miz -> imiz
    if re.match("[ıiuü]n[ıiuü]n", "".join(yeni)) and kisa[-1:] in "\u0627\u062f\u0630\u0631\u0632\u0698\u0648":
        return None                        # bitişmeyen harften sonra -ının: Hayrat'ta ی çoğu kez kalır (dördünün دردینڭ)
    if "".join(yeni) not in rules._IYELIK_HAL and not rules.ek_guvenilir(r, yeni):
        return None                        # kısa kökte ek yazımı güvenilmez (oğl + unuz+a): eski yol kalır
    return (kisa, h[1]), yeni


_ILE = ("la", "le", "yla", "yle")
_KOPULA = {"dır", "dir", "dur", "dür", "tır", "tir", "tur", "tür"}   # ile + -dır (tedâhülüyledir) olur


def _turkce_uzun_kok(w, hit, sufs):
    """Tur KE3: Arapça/Farsça kısa kök + ek ayrımında kelimenin başı daha uzun bir Türkçe (Zemberek) kökse ve o kök sözlükte yoksa
    ayrım tesadüftür: halının = halı + nın. KAPALI (OSM_UZUN_KOK=1 açar): Hayrat ölçümünde 17 düzelen, 30 bozulan —
    Zemberek kök listesi Arapça alıntıları da içeriyor (hava, mana, sır, pahalı)."""
    if _os.environ.get("OSM_UZUN_KOK", "0") == "0" or str(hit[1]) not in _DERIN_KOKEN | {"sozlukler"}:
        return False
    from . import kok as _kok
    r = len(w) - len("".join(sufs))
    for L2 in range(len(w) - 1, r, -1):
        p = w[:L2]
        if p in _kok.ZKOK and not _get(p) and p not in HAYRAT_ANAHTAR and len(p) >= 4 \
                and (_kok._ek_gecerli(p, w[L2:], "N") or _kok._ek_gecerli(p, w[L2:], "V")):
            return True
    return False


_IYYE_EK_RE = re.compile(r"^(.{3,}iyye)(m?)(nin|in|le|i|e|den|de|dir|dır)?$")
_IYYE_EK_YAZ = {"nin": "نڭ", "in": "ڭ", "le": "له", "i": "ی", "e": "ه", "den": "دن", "de": "ده", "dir": "در", "dır": "در", None: ""}


def _iyye_ekli(w: str):
    """Tur AB2 (22 Kasım 2026, Hayrat sınavı): Arapça nisbe müennesi -iyye + ek. ebediyye+nin ابدیه‌نڭ (ebediyyen ابدیًّا + in değil);
    iyelik -m: kat'iyye+m+le قطعیه‌مله، Kur'âniyye+m+i قرآنیه‌می، ebediyye+m+e ابدیه‌مه (Hayrat). -iyye kökü sözlükte ya da türevle bulunmalı."""
    m = _IYYE_EK_RE.match(w)
    if not m or (not m.group(2) and m.group(3) != "nin"):
        return None
    if m.group(2) and m.group(3) == "nin":
        return None
    h = _get(m.group(1))
    if not h:
        # ebediyyet/külliyyet sözlükte olduğu için türev kuralı ebediyye'yi kurmaz: nisbeden (ebedî ابدی + ه) kurulur
        for g in (m.group(1)[:-4] + "\u00ee", m.group(1)[:-4] + "i"):
            n = _get_turevsiz(g)
            kb = _get_turevsiz(m.group(1)[:-4])
            if n and kb and str(n[0]).strip().endswith("\u06cc") and str(kb[0]).strip() and \
                    _turev._sade(str(n[0]).strip()[:-1]) == _turev._sade(str(kb[0]).strip()):
                h = (str(n[0]).strip() + "\u0647", "turev")
                break
    if not h or not str(h[0]).strip().endswith("\u0647"):
        return None
    yazi = h[0].strip() + "\u200c" + ("\u0645" if m.group(2) else "") + _IYYE_EK_YAZ[m.group(3)]
    return (yazi, h[1]), []


def lookup_with_suffix(word: str):
    """Tur A/B (13 Ekim): -la/-le (ile) ekinden sonra yalnız -dır ya da y'li ek gelebilir (fayda + la + nın, açık + la + sın, buda + la + lar
    değil: fiil; tedâhülüyledir, süsleyici kalır). Öyle bir ayırma bulunursa
    sözlük yolu kullanılmaz (kural motoru + kök sözlüğü)."""
    _iy = _iyye_ekli(turkish_lower(word).strip().replace("\u2019", "'").replace("\u2018", "'"))
    if _iy:
        return _iy
    hit, sufs = _lookup_with_suffix_ic(word)
    if hit and sufs and _turkce_uzun_kok(turkish_lower(word).strip(), hit, sufs):
        return None, []                    # Tur KE3: halı+nın (حالنڭ değil), kural motoru + kök sözlüğü
    _w = turkish_lower(word).strip()
    if hit and sufs and "\u06ad" not in hit[0] and not _ek_sirasi_gecerli(sufs) and _zemberek_uzun_kok(_w, sufs):
        # (kökünde ڭ olan Türkçe söz: son+uncu صوڭونجی، ön+cü اوڭجی; kural motoru ڭ'yi bilmez, sözlük yolu kalır)
        return None, []                    # Tur ZK: puan+ın (pu+a+nın پوه‌نڭ değil), düzen+i+ni (düz+e+nin+i değil)
    if hit and len(sufs) > 1 and any(e in _ILE and n not in _KOPULA and n[:1] != "y" for e, n in zip(sufs, sufs[1:])):
        return None, []
    if hit and len(sufs) > 1 and any(n in _T_EKLER_SES and e[-1:] in "aeıioöuü" for e, n in zip(sufs, sufs[1:])):
        return None, []                    # Tur C: ünlüden sonra t'li ek olmaz (kork+u+tur değil: korkut+ur): kural motoru
    if not hit:
        m = _KI_RE.match(turkish_lower(word).strip())
        if m:
            h2, s2 = lookup_with_suffix(m.group(1))
            if h2 and " " not in h2[0]:
                # Tur C: …daki + ni (önlerindekini اوڭلرنده‌كینی، yanlarındakini); 25 Kasım: yalın -daki de (anlamındaki آڭلامنده‌كی:
                # "anlam" sözlükte, "anlamında" doğru yazılıyor, -ki gelince kural motoruna düşüp آنلامنده‌كی oluyordu; El Camiul 684 kez)
                return h2, list(s2) + ["ki"] + ([m.group(2)] if m.group(2) else [])
    return hit, sufs


_KI_RE = re.compile(r"^(.{3,}?[dt][ae])ki(ni|nı|ne|na|nde|nda|nden|ndan|nin|nın|ler|lar|leri|ları|lerini|larını|lerine|larına|"
                    r"lerinin|larının|lerinden|larından|lerde|larda|lerden|lardan|yle|yla)?$")


def _lookup_with_suffix_ic(word: str):
    """(hit, ekler_listesi) dondurur. hit tam eslesme ise ekler_listesi
    bos listedir. Birden fazla ek ust uste binmisse (orn. yildiz+lar+a)
    EKLERI TEK TEK, en uzun eslesenden baslayarak ardisik soyar - boylece
    'yildizlara' -> 'yildiz' + ['lar','a'] gibi coklu ek de yakalanir."""
    w = turkish_lower(word).strip()
    hit = _get(w)
    if hit:
        return hit, []

    peeled = []
    current = w
    for _ in range(3):  # en fazla 3 ek ust uste (guvenlik siniri)
        hit = _get(current)
        if hit and not _ilgi_koku_mu(current, hit, list(reversed(peeled))):
            return hit, list(reversed(peeled))
        ik = _iyelik_kisa(current, hit, list(reversed(peeled)))
        if ik:
            return ik
        # Tek bir ek ayrılınca sözlükte bulunan kökler varsa, kökü EN UZUN olanı seç
        # (ahirete -> ahiret + e; "ahire + te" değil).
        direct = [(suf, _get_soft(current[: -len(suf)])) for suf in LOOKUP_SUFFIXES
                  if current.endswith(suf) and len(current) - len(suf) >= 2
                  and _ek_ses_uygun(current[: -len(suf)], suf)]
        direct = [(suf, h) for suf, h in direct if h and not _ilgi_koku_mu(current[: -len(suf)], h, [suf])]
        if direct:
            suf, h = min(direct, key=lambda x: len(x[0]))
            ik = _iyelik_kisa(current[: -len(suf)], h, list(reversed(peeled + [suf])))
            if ik:
                return ik
            return h, list(reversed(peeled + [suf]))
        best_suf = None
        for suf in LOOKUP_SUFFIXES:
            if current.endswith(suf) and len(current) - len(suf) >= 2 and _ek_ses_uygun(current[: -len(suf)], suf):
                if best_suf is None or len(suf) > len(best_suf):
                    best_suf = suf
        if not best_suf:
            break
        peeled.append(best_suf)
        current = current[: -len(best_suf)]

    hit = _get(current)
    if hit and not _ilgi_koku_mu(current, hit, list(reversed(peeled))):
        return hit, list(reversed(peeled))
    return _derin_kok(w)


# İsim ekleri (iyelik, çoğul, hâl, ilgi, -ki): üst üste bindiklerinde kökü bulmak için (âyetlerimizi -> âyet + ler+imiz+i)
_ISIM_EKLERI = {e for e in LOOKUP_SUFFIXES if not e.startswith(("c", "ç"))} | {
    "imiz", "ımız", "umuz", "ümüz", "iniz", "ınız", "unuz", "ünüz", "miz", "mız", "muz", "müz", "niz", "nız", "nuz",
    "nüz", "ki", "nde", "nda", "ne", "na", "ni", "nı", "nu", "nü", "deki", "daki", "teki", "taki", "ndeki", "ndaki"}
_DERIN_KOKEN = {"ar", "fa", "ar-fa", "fa-ar"}
# Türkçe kök (tur 1b+3, 12 Ekim): Hayrat'ta yazımı belli Türkçe kelime de derin köke girer (yurtlarınızdan -> یورتلریڭزدن). Yalnız Hayrat
# anahtarı, yalnız tam eşleşme; ek önünde yumuşamış son ünsüz Türkçe yazımla yumuşar (toprağ- -> طوپراغ، ağac- -> آغاج). OSM_DERIN_TR=0 kapatır.
_DERIN_TR = _os.environ.get("OSM_DERIN_TR", "1") != "0"
_TR_YUMUSAMA = {"ğ": ("k", {"\u0642": "\u063a", "\u0643": "\u0643"}), "b": ("p", {"\u067e": "\u0628"}), "c": ("ç", {"\u0686": "\u062c"})}


def _derin_kok_hit(kok):
    hit = _get_soft(kok)
    if hit and hit[1] in _DERIN_KOKEN:
        return hit
    if not _DERIN_TR:
        return None
    h = DICTIONARY.get(kok)
    if h and h[1] == "tr" and kok in HAYRAT_ANAHTAR:
        return h
    y = _TR_YUMUSAMA.get(kok[-1:])
    if y and len(kok) >= 3 and not (kok[-3:-2] in ("d", "t") and kok[-2:-1] in ("ı", "i", "u", "ü")):   # -dığ- (gördüğü كوردیكی) -dık değil (gördük كوردك)
        sert = kok[:-1] + y[0]
        h = DICTIONARY.get(sert)
        if h and h[1] == "tr" and sert in HAYRAT_ANAHTAR and h[0][-1:] in y[1]:
            return (h[0][:-1] + y[1][h[0][-1]], "tr")
    return None


def _derin_kok(w: str):
    """Greedy ayırma bulamazsa: en uzun Arapça/Farsça sözlük kökünü, kalanı en çok beş isim ekine (iyelik, çoğul, hâl,
    -ki) bölünebilecek şekilde arar (âyetlerimizi -> âyet + leri+miz+i). Üç ve daha fazla ekte kök en az 4 harf."""
    from . import rules  # döngüsel içe aktarma olmasın diye burada

    def bol(x, n):
        """x'in bütün geçerli ek bölümleri (ek sırası kurallara uyan)."""
        if not x:
            yield []
            return
        if n == 0:
            return
        for i in range(min(len(x), 5), 0, -1):
            e = x[:i]
            if e in _ISIM_EKLERI:
                for kalan in bol(x[i:], n - 1):
                    yield [e] + kalan

    if rules._fiil_ayir(w):          # Türkçe fiil çekimi (yaratan, saydınız, dediniz): kural motoru yazar
        return None, []
    yedek = None
    for L in range(len(w) - 1, 2, -1):
        kok = w[:L]
        hit = _derin_kok_hit(kok)
        if not hit:                                # Arapça/Farsça kök ya da Hayrat'taki Türkçe kök
            continue
        ekler = next((e for e in bol(w[L:], 5) if rules.ek_sirasi_gecerli(e)), None)
        if ekler is None or not _ek_ses_uygun(kok, ekler[0]):
            continue
        if hit[0].endswith("\u06ad") and kok.endswith(("in", "ın", "un", "ün")) and not ekler[0].startswith("ki"):
            continue                               # ilgi/2. kişi biçimi kök değil: edin ایدڭ + sin, gördüğün كوردیكڭ + de
        if kok.endswith(("lar", "ler")) and ekler[0][:1] in ("ı", "i"):
            continue                               # çoğul + iyelik: yurt + ları+nız (یورتلریڭز), yurtlar + ınız (یورتلرڭز) değil
        ik = _iyelik_kisa(kok, hit, ekler)
        if ik:
            yedek = yedek or ik                    # oğlu + nu -> oğl + unu (اوغلنی): daha kısa bir sözlük kökü bulunmazsa kullanılır
            continue
        if _iyelik_kok_mu(kok, hit, ekler):
            continue                               # iyelik biçimi + n'li/m'li ek: kitab + ınız (كتابڭز), kitabı + nız (كتابیڭز) değil
        if kok[-1] in "aeıioöuüâîû" and ekler[0][0] in "tç":   # ünlüden sonra sert ek olmaz (yara+tır değil)
            continue
        if len(ekler) >= 3 and len(kok) < 4:
            continue
        if len(ekler) <= 2 and len(kok) < 3:
            continue
        return hit, ekler
    return yedek or (None, [])


# Tur TV (14 Kasım 2026): sözlükte olmayan Arapça/Farsça türev (mucizevi -> معجزوی) kökün yazılışıyla kurulur (engine/turev.py).
from . import turev as _turev
_get_turevsiz = _get


def _get(key: str):
    return _get_turevsiz(key) or (None if key in _CIKAR else _turev.turet(key, _get_turevsiz))
