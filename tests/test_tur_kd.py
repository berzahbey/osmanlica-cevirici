"""Tur KD (28 Kasım 2026, 9 belgelik çıktı denetimi): genel kural ve kelime düzeltmeleri.
UA ünlü dizisi, ZK sözlükte kısa kök + aykırı ek dizisi, KN kökün parçası -In, MY ünlüyle biten fiil + olumsuz -mIyor, KS kısaltma ve
selâm, ÇY2 eke şedde, KA yapay zekâ ad yazılışı, PDF paragraf, kelime düzeltmeleri (duzeltmeler.tsv)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ.setdefault("YZ_SOZLUK", "/yok")
from app.engine.transliterator import transliterate_text as T

B = []


def ok(k, ad):
    B.append(bool(k))
    print(("GECTI " if k else "KALDI ") + ad)


def es(latin, osm, ad=None):
    o = T(latin).strip()
    ok(o == osm, ad or f"{latin} -> {osm} (çıkan {o})")


# UA: ünlüden sonraki a/e
es("puan", "پوان"); es("kuantum", "قوانتوم"); es("fuar", "فوار"); es("manuel", "مانوئل"); es("ideal", "ایده‌آل")
# ZK: pu+a+nın değil puan+ın; düz+e+nin+i değil
es("puanın", "پوانڭ"); es("kuantuma", "قوانتومه")
ok("ڭ" not in T("düzenini"), "düzenini ڭ almaz")
es("sonuncuyu", "صوڭونجویو", "ڭ'li Türkçe kök (son) sözlük yolunda kalır"); es("yönelik", "یوڭلیك", "fiil kökü + -ik eskisi gibi")
es("cinsel", "جنسل")
# KN: -In kökün parçası
es("yayın", "یایین"); es("beyinle", "بیینله"); es("zeminle", "زمینله"); es("kendinle", "كندڭله", "kendinle ilgi eki kalır")
es("bakın", "باقڭ", "emir -In kalır")
# MY: olumsuz -mIyor
es("okumuyorum", "اوقومییورم"); es("yürümüyor", "یورومییور"); es("gömüyor", "كومویور", "göm-üyor olumsuz değil")
es("umuyorum", "اومویورم", "um-uyor olumsuz değil")
# KS: kısaltma, SAV, selâm
es("ABD", "آ.ب.د"); es("ABD'de", "آ.ب.د.ده"); es("MEP", "م.ا.پ"); es("LGS", "ل.ك.س")
ok(T("ZEYD, ZEYNEP VE MUHAMMED SAV").strip() == "زید، زینب و محمّد علیه الصلاة والسلام", "başlıkta ZEYD kelime, SAV açık")
es("Selamun aleyküm", "سلامٌ علیكم"); es("abd", "عبد", "küçük harfli abd kelime")
# ÇY2: şedde
es("niye", "نیه"); es("niyet", "نیّت"); es("niyetlerini", "نیّتلرینی"); es("seviyeye", "سویّه‌یه"); es("seviye", "سویّه")
# KD: kelime düzeltmeleri
es("metin", "متن"); es("metinler", "متنلر"); es("metinle", "متنله"); es("iktisat", "اقتصاد"); es("hala", "حالا")
es("medya", "مدیا"); es("nitelikli", "نیتلیكلی"); es("hadaret", "حضارت"); es("munzabıt", "منضبط"); es("mutsuz", "موتسز")
es("mutlu", "موتلی", "mutlu Hayrat yazımı kalır")
# PDF paragraf
try:
    import fitz, tempfile
    from app.extractors.extract import extract_from_pdf
    d = fitz.open(); p = d.new_page()
    p.insert_text((50, 72), "Birinci satir burada bitmiyor ve")
    p.insert_text((50, 86), "ikinci satirda devam ediyor.")
    p.insert_text((300, 800), "7")
    yol = os.path.join(tempfile.mkdtemp(), "a.pdf"); d.save(yol)
    t = extract_from_pdf(yol)
    ok(t.strip() == "Birinci satir burada bitmiyor ve ikinci satirda devam ediyor.", f"PDF satırları paragrafa birleşir ({t!r})")
except ImportError:
    print("ATLANDI PDF (PyMuPDF yok)")
print("SONUC:", "HEPSI GECTI" if all(B) else f"{B.count(False)} TEST KALDI")
sys.exit(0 if all(B) else 1)
