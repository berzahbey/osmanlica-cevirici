"""Tur AK (30 Kasım 2026, 90 kitaplık çıktı denetimi): Latin harfli Arapça kalıplar tek parça, Arapça aslıyla.
Kelime kelime çevrilince "lâ ilâhe illallah" لا الهه الا الله، "Allah-û Ekber" الله او اكبر، "Sübhânellah" سبحانلح
oluyordu (397 yanlış). Tablo: app/data/arapca_kaliplar.tsv."""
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


# şehadet (şapkalı/şapkasız, ek, kesme, tırnak)
es("Lâ ilâhe illallah.", "لا اله الّا اللّه.")
es("la ilahe illallah", "لا اله الّا اللّه")
es("La ilâhe illalah", "لا اله الّا اللّه")
es("lâ ilahe illallâhu", "لا اله الّا اللّه")
es("lâ ilâhe illâ hû", "لا اله الّا هو")
es("\"La ilahe illallah\"ı söyle", "\"لا اله الّا اللّه\"ی سویله")
es("Eşhedü en lâ ilâhe illallah", "اشهد ان لا اله الّا اللّه")
es("ve eşhedü enne Muhammeden abduhu ve Resûluhu", "واشهد انّ محمّداً عبده ورسوله")
es("Muhammedün Resûlullah", "محمّد رسول اللّه")
# tekbir
es("Allah-û Ekber.", "اللّه اكبر."); es("Allahüekber", "اللّه اكبر"); es("Allahu ekber!", "اللّه اكبر!")
# besmele, hamdele, tesbih
es("Bismillahirrahmanirrahim", "بسم اللّه الرّحمن الرّحیم")
es("Bismillâhirrahmânirrahaîm", "بسم اللّه الرّحمن الرّحیم", "OCR'lı besmele")
es("Bismillah", "بسم اللّه")
es("Elhamdülillah", "الحمد للّه")
es("elhamdülillahi rabbil-âlemin", "الحمد للّه ربّ العالمین")
es("Sübhânellah", "سبحان اللّه")
es("sübhanallahi velhamdülillahi ve lâ ilâhe illallahu vallahu ekber",
   "سبحان اللّه والحمد للّه ولا اله الّا اللّه واللّه اكبر")
# selâm
es("Esselâmü aleyküm ve rahmetullah", "السّلام علیكم ورحمة اللّه")
es("es-selamu aleyküm", "السّلام علیكم")
es("Selâmün aleyküm", "سلامٌ علیكم")
es("ve aleykümüsselâm", "وعلیكم السّلام")
# diğer
es("Allah celle celâlühû", "الله جلّ جلاله")
es("tebâreke ve teâlâ", "تبارك وتعالی")
es("inşallah", "ان شاء اللّه"); es("maşallah", "ما شاء اللّه")
es("sallallahü aleyhi ve sellem", "صلّی اللّه علیه وسلّم")
es("radıyallahu anh", "رضی اللّه عنه"); es("radıyallahu anha", "رضی اللّه عنها")
es("estağfirullah", "استغفر اللّه")
# ekler
es("Musa aleyhisselâmın", "موسی علیه السّلامڭ")
es("aleyhisselâmdı", "علیه السّلامدی", "ek-fiil")
es("PeygamberAleyhisselam", "پیغمبر علیه السّلام", "bitişik OCR ayrı yazılır")
# dokunulmaması gerekenler
es("Bundan sonra eğer değil.", "بوندن صوڭره اگر دگل.")
ok("الّا" not in T("Allah'ın ilahi adaleti"), "Allah'ın ilahi adaleti kalıp sayılmaz")
ok("ما شاء" not in T("masa ile sandalye"), "masa kalıp sayılmaz")
print(f"{sum(B)}/{len(B)}")
sys.exit(0 if all(B) else 1)
