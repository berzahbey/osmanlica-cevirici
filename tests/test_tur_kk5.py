"""Tur AK5 + KD5 + KK5 (7 Aralık 2026, 211 kitabın denetimi) gerileme testi.
AK5: besmele/salavat/şehadet/istiğfar varyantları tek parça Arapça; şapkalı ekli kalıp ("celle celâlühûnûn").
KD5: Hayrat'ta ve Redhouse'ta başka yazılan sık kelimeler (aşırı, ünlü, istek, idam, erken, karşına, takiyye, post).
KK5: sunucudaki yeni köken kayıtlarından çıktıyı bozanlar kırmızı listede (tartışma, farklılık, sonsuzluk, üzre …).
  docker run --rm -v "$PWD":/k -w /k -e YZ_SOZLUK=/yok --entrypoint python3 berzahbey/osmanlica-cevirici:latest tests/test_tur_kk5.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ.setdefault("YZ_SOZLUK", "/yok")
from app.engine.transliterator import transliterate_text as T
from app.engine import yz_kayit

kalan = 0


def ok(k, ad):
    global kalan
    kalan += not k
    print(("GECTI " if k else "KALDI ") + ad)


def es(latin, osm):
    o = T(latin).strip()
    ok(o == osm, f"{latin} -> {o} (beklenen {osm})")


def var(latin, parca):
    o = T(latin)
    ok(parca in o, f"{latin} -> {o} (içinde {parca})")


# AK5
for b in ("Bismillâhirrahmaenirrahim", "Bismillâhirrehmanirrahim", "Bismillâhirrahmanirrehim", "Bismillâhirrehmenirrehim",
          "Bismillahirrahmanirahim", "Bismillâhirahmânirrahîym", "Bismillâhirrahmâmirrahîym", "Bismillâhirrahmanırrahim"):
    es(b, "بسم اللّه الرّحمن الرّحیم")
es("Bismillâhirrahîym", "بسم اللّه الرّحیم")
var("Bismillâhillezî lâ yedurru", "بسم اللّه الّذی")
var("Esselâtü vesselâmü aleyke yâ Resulullah", "الصّلاة والسّلام علیك")
var("“Esselâtü ve's-selâmü aleyke yâ resülâllâh” dedi.", "الصّلاة والسّلام علیك")
var("yâ Habiballah", "حبیب اللّه")
var("Fesübhanellah! Ne garip.", "فسبحان اللّه")
var("Allahu la ilahe illa huvel hayyul kayyum.", "لا اله الّا هو الحیّ القیّوم")
var("Allâhü lâ ilâhe illâ hüvelhayyülkayyûm", "لا اله الّا هو الحیّ القیّوم")
var("lâ ilâhe illâ huver-rahmânur-rahiym", "لا اله الّا هو الرّحمن الرّحیم")
var("lâ ilâhe illâ huvel aziyzul hakiym", "لا اله الّا هو العزیز الحكیم")
var("\"Estağfirullahelazim ellezî\"", "استغفر اللّه العظیم")
es("Estağfirullah", "استغفر اللّه")
var("Elhamdulillâhilleziy ezâkaniy", "الحمد للّه الّذی")
var("Allah celle celalühûnûn senin", "جلّ جلاله")
ok("جللحونون" not in T("Allah celle celalühûnûn senin"), "celle celâlühûnûn kelime kelime çevrilmez")
es("Bismillah", "بسم اللّه")                       # eski kalıplar bozulmaz
var("Lâ ilâhe illallah", "لا اله الّا اللّه")

# KD5
for latin, osm in (("aşırı", "آشیری"), ("ünlü", "اوڭلی"), ("istek", "ایستك"), ("isteği", "ایستگی"), ("isteğe", "ایستگه"),
                   ("istekler", "ایستكلر"), ("idam", "اعدام"), ("erken", "ایركن"), ("felce", "فلجه"), ("karşına", "قارشوڭه"),
                   ("takiyye", "تقیّه"), ("post", "پوست")):
    es(latin, osm)
for latin, osm in (("istemek", "ایسته‌مك"), ("istemez", "ایسته‌مز"), ("isteyen", "ایسته‌ین")):
    es(latin, osm)                                     # fiil kökü iste- yine ünlüsüyle

# KK5: kırmızı listedeki yeni kayıtlar uygulanmaz (kayıt saklanır)
for kok, yaz in (("tartışma", "ترتیشمه"), ("farklılık", "فرقلیق"), ("sonsuzluk", "سنسوزلوك"), ("pazartesi", "پزرتسی"),
                 ("üzr", "عذر"), ("tuğla", "طغلا"), ("iten", "عتن"), ("ili", "الی")):
    ok(yz_kayit.yz5_red({"kelime": kok, "kok": kok, "yazilis": yaz, "koken": "ar"}) == "ikinci_gorus", f"kırmızı liste: {kok} {yaz}")

print("SONUC: HEPSI GECTI" if not kalan else f"SONUC: {kalan} TEST KALDI")
