"""Tur AK2 (1 Aralık 2026, çıktı denetimi): AK'da kaçan kalıp yazımları — tek l'li/bitişik şehadet (ilallah, lâilâhe,
illellah, ill'Allah, ıllallahu), "lâ ilâhe illâ hû/ente", yalnız "lâ ilâhe", tekil selâm (aleyke, eyyühe'n-nebiyyü),
"elhamdülilah/el-Hamdu lillâh", "te'âlâ/taâlâ", OCR'lı "Bismiİlâhi". 90 kitapta 174 satırdan 166'sı düzeldi."""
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


def var(latin, parca):
    o = T(latin)
    ok(parca in o, f"{latin} içinde {parca} (çıkan {o})")


es("la ilahe ilallah", "لا اله الّا اللّه")
es("Lâilâhe illallâh", "لا اله الّا اللّه")
es("lâ ilâhe illellah", "لا اله الّا اللّه")
es("Lâ ilahe ill'Allah.", "لا اله الّا اللّه.")
es("La ilahe illa-AllaHU", "لا اله الّا اللّه")
es("lâ ilahe ilal-lah", "لا اله الّا اللّه")
es("Eşhedü en lâ ilâhe ıllallahu", "اشهد ان لا اله الّا اللّه")
es("Lâ ilâhe illâ Hüve", "لا اله الّا هو")
es("la ilahe illahû", "لا اله الّا هو")
var("Lâ ilâhe illâ ente sübhâneke", "لا اله الّا ")
var("fakat \"la ilahe\" demezmiş", "لا اله\"")
es("lâ ilahe ilallah'tır", "لا اله الّا اللّهدر")
es("Esselâmü aleyke", "السّلام علیك")
es("es-selâmu aleyke ve rahmetullahi ve berekatuhu", "السّلام علیك ورحمة اللّه وبركاته")
es("Esselâmu aleyke eyyühennebiyyü", "السّلام علیك ایّها النّبیّ")
es("Elhamdülilah", "الحمد للّه")
es("el-Hamdu lillâh", "الحمد للّه")
es("el-hamdülillahi rabbi'l-âlemin", "الحمد للّه ربّ العالمین")
es("tebâreke ve te'âlâ", "تبارك وتعالی")
es("tebareke ve taâla", "تبارك وتعالی")
es("Bismiİlâhirrahmânirrahîm", "بسم اللّه الرّحمن الرّحیم")
var("bismillahı söyle", "بسم اللّهی")
ok("لا اله" not in T("Allah'ın ilahi adaleti"), "ilahi adalet kalıp sayılmaz")
ok("الّا" not in T("ille de gel"), "ille kalıp sayılmaz")
print(f"{sum(B)}/{len(B)}")
sys.exit(0 if all(B) else 1)
