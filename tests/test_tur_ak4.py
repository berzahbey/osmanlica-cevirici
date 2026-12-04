"""Tur AK4 (4 Aralık 2026, çıktı denetimi): selâm cevabının bitişik/kesmeli yazılışları (aleykümüsselâm, aleykumu's-selâm,
Aleykümselâm, aleykesselâm, aleyke's-selâmu), "selâmun/selâmım aleyke", "(ve) rahmetullah(i) (ve berakâtühü)" (رحمت الله
yazılıyordu), bitişik "verahmetullah", tek başına "aleykum" (آلیقوم). Rahmetullâh-i Hindî'nin izafeti yazılmaz."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ.setdefault("YZ_SOZLUK", "/yok")
from app.engine.transliterator import transliterate_text as T

B = []


def ok(k, ad):
    B.append(bool(k))
    print(("GECTI " if k else "KALDI ") + ad)


def var(latin, parca):
    o = T(latin)
    ok(parca in o, f"{latin} içinde {parca} (çıkan {o})")


var("selâmı alan da ve aleykumu's-selâm diye karşılık verir.", "وعلیكم السّلام")
var("Ve aleykümüsselâm. Şayet", "وعلیكم السّلام")
var("Bayındır: Aleykümselâm", "علیكم السّلام")
var("«Aleyküm selâm.", "علیكم السّلام")
var('"Aleykesselâm ve rahmetullah" diye', "علیك السّلام ورحمة اللّه")
var("üzere ve aleyke's-selâmu dedi", "وعلیك السّلام")
var("selâmun aleyke (selâm senin üzerine olsun)", "سلامٌ علیك")
var('Eğer "Selâmım aleyke ve rahmetullah" diyecek', "سلامٌ علیك ورحمة اللّه")
var("esselâmu aleyke verahmetullah dediler.", "السّلام علیك ورحمة اللّه")
var('"esselamu aleykum verahmetullah" diyerek', "السّلام علیكم ورحمة اللّه")
var("Ve aleykumusselam ve rahmetullahi ve berekâtühü.", "وعلیكم السّلام ورحمة اللّه وبركاته")
var("lafzı da \"aleykum\" takdiri ile", "\"علیكم\"")
var("Bunu Hâcc Rahmetullâh-i Hindî adında", "رحمة اللّه هندی")
for s in ["Allah'ın selâmı, rahmeti ve bereketi", "rahmet ve selâm etsin", "selâmeti ve rahmeti"]:
    o = T(s)
    ok("رحمة" not in o and "علیك" not in o, f"dokunulmaz: {s} ({o})")

print(f"{sum(B)}/{len(B)}")
sys.exit(0 if all(B) else 1)
