"""Tur KB (29 Kasım 2026): kelimenin anlamı cümleden: Batı'nın (yön) / bâtının; bugünkü metinde tek anlamlı masal, şema, sahi,
kamera; kesmeli ad + kaynaştırmalı ek kesmesiz başka kelimeyle karışmaz (Batı'nın باتینڭ, batının باطنڭ değil)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ.setdefault("YZ_SOZLUK", "/yok")
from app.engine.transliterator import transliterate_text as T

B = []


def var(latin, parca, yok=None):
    o = T(latin)
    k = parca in o and (yok is None or yok not in o)
    B.append(k)
    print(("GECTI " if k else "KALDI ") + f"{latin} -> {o}")


var("Batı'nın şehirleri", "باتینڭ", "باطن")
var("Batı’nın kültürü", "باتینڭ", "باطن")
var("Varsın ona Doğunun ve Batının şehirleri ağlasın!", "باتینڭ", "باطن")
var("Ama Batının tebcil ettiği", "باتینڭ", "باطن")
var("O Batının da zahirin de sahibidir.", "باطنڭ")
var("derinliği vardır, bu batının ardından da", "باطنڭ")
var("zahir ve batın ilimleri", "باطن")
var("Bir masal anlattı.", "ماصال"); var("masalları", "ماصاللری")
var("bir şema çizebiliriz", "شما", "شمعه")
var("Sahi biz ölünce", "صحی", "ساهی")
var("basın kameraları", "قامرالری", "قمره")
var("ülkelerin ülkelerinde bölgelerin", "اولكه‌لرنده"); var("kaya ilgi dayanak", "ایلكی", "علاقه")
# bozulmayanlar
var("Kur'an'ın", "قرآنڭ"); var("Hakk'a", "حقّه"); var("Medine'nin", "مدینه‌نڭ"); var("Ali'nin", "علینڭ")
print("SONUC:", "HEPSI GECTI" if all(B) else f"{B.count(False)} TEST KALDI")
sys.exit(0 if all(B) else 1)
