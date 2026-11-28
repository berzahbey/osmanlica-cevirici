"""Tur GF3 (28 Kasım 2026): Hayrat kef/gef tablosu (app/data/hayrat_gef.tsv) gerçekten kullanılır. Tablo (Latin, anahtar) ile
yükleniyor ama yalnız anahtarla aranıyordu; hiç bulunmadığı için Hayrat'ın kuraldan ayrıldığı kelimeler kurala göre yazılıyordu."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from app.engine import gef
from app.engine.transliterator import transliterate_text as T

B = []


def ok(k, ad):
    B.append(bool(k))
    print(("GECTI " if k else "KALDI ") + ad)


uyan = sum(1 for (lat, key), d in gef.TABLO.items() if lat != "*" and gef.desen(gef.kelime(lat, key)) == d)
toplam = sum(1 for (lat, _k) in gef.TABLO if lat != "*")
ok(toplam > 1000 and uyan == toplam, f"Hayrat tablosundaki her kelime Hayrat'taki gibi yazılır ({uyan}/{toplam})")
ok(gef.kelime("döver", "دوكر") == "دوگر", "döver دوگر (Hayrat; kural ك derdi)")
ok(gef.kelime("dergâhınızda", "دركاهڭزده") == "دركاهڭزده", "dergâhınızda دركاه (Hayrat; kural گ derdi)")
ok(gef.kelime("değillerse", "دكللرسه") == "دكللرسه", "değillerse دكللرسه (Hayrat)")
ok(gef.kelime("eğer", "اكر") == "اگر" and gef.kelime("gibi", "كبی") == "كبی", "kural kelimeleri değişmez (eğer اگر, gibi كبی)")
ok("دوگر" in T("Adam onu döver."), "cümlede de Hayrat yazımı")
print("SONUC:", "HEPSI GECTI" if all(B) else f"{B.count(False)} TEST KALDI")
sys.exit(0 if all(B) else 1)
