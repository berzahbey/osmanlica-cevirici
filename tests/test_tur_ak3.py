"""Tur AK3 (3 Aralık 2026, çıktı denetimi): AK2'den sonra kalan kalıplar — tek başına "eşhedü en" / "(ve) eşhedü enne"
(اشهد اڭ / اشهدی اننه yazılıyordu), "lâ ilâhe illellahü'l-hayyü'l-kayyûm", bitişik "elhamdülillahillezî", OCR'lı
"esselâmü aleykeyâ", sonu "ü"süz "abduhu ve rasuluh"."""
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


var('"Eşhedü en lailâhe illa Fadlullah" denmesini', "اشهد ان لا اله الّا")
var("eşhedü en lâ ilâhe illallah", "اشهد ان لا اله الّا اللّه")
var("Eşhedu en lailahe illallah ve eşhedu enne Muhammeden abduhu ve rasuluh", "واشهد انّ محمّداً عبده ورسوله")
var("ve eşhedü enne Aliyyen veliyyullah", "واشهد انّ")
var("Eşhedü enne", "اشهد انّ")
var('"Lâ ilâhe illellahül hayyül kayyum." Zikri', "لا اله الّا اللّه الحیّ القیّوم")
var("El-hamdülillahillezi ehyani", "الحمد للّه الّذی")
var("'Esselâmü aleykeyâ Rasûlallah!'", "السّلام علیك یا")
# kalıp olmayan
for s in ["kendi en iyi hali", "en güzel söz", "Lâ ilâhe illallah dedi.", "Elhamdülillah Müslüman'ım"]:
    o = T(s)
    ok("اشهد" not in o and "القیّوم" not in o and "الّذی" not in o, f"dokunulmaz: {s} ({o})")

print(f"{sum(B)}/{len(B)}")
sys.exit(0 if all(B) else 1)
