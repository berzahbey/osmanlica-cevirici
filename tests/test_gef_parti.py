"""Tur GF2 (28 Kasım 2026): Stüdyo kitabı ~12.000 harflik partiler hâlinde (satırlar arasında ¶) gönderir. Kef/gef (ve Hayrat çift
yazım) eşlemesi bütün partide kayıyordu: aynı kitapta eğer اكر/اگر, değil دكل/دگل karışık çıkıyordu. Parti hâlinde çeviri, satır satır
çeviriyle aynı olmalı."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from app.engine.transliterator import transliterate_text as T

AY = "¶"
duz = [
    "Sonradan gelen kimse eğer salihlerden ise halef denilir. Eğer salih kimselerden değilse half denilir.",
    "Arkadaşlık herhangi bir durumda bir şey ile birlikte olmak demektir. Eğer bu sürekli olursa en mükemmel derecesidir.",
    "Rasulullah gizlice değil, yüksek sesle şöyle buyurduğunu dinledim: Benim velilerim değildir.",
    "Diğer âlimler ise bu görüşe katılmamış, ettiği yeminin geçerli olmadığını söylemişlerdir.",
]
# Osmanlıcada kelime sayısı azalan satırlar (bitişik soru eki: söyler mi سویلرمی): partinin başında toplanınca eşleme köşegenden
# 10 kelimeden fazla kayar (gerçek kitapta ölçülen kayma ~25 kelime)
kayan = "Söyler mi, bilir mi, görür mü, gelir mi, yazar mı, okur mu, duyar mı, anlar mı? Eğer değil ise diğer ettiği de değil."
satirlar = [kayan] * 40 + [duz[i % len(duz)] for i in range(80)]
toplu = [p.strip() for p in T(("\n" + AY + "\n").join(satirlar)).split(AY)]
tek = [T(s).strip() for s in satirlar]
B = []


def ok(k, ad):
    B.append(bool(k))
    print(("GECTI " if k else "KALDI ") + ad)


ok(len(toplu) == len(tek), "parça sayısı tutar")
fark = sum(a != b for a, b in zip(toplu, tek))
ok(fark == 0, f"parti hâlinde çeviri satır satır çeviriyle aynı (farklı satır: {fark})")
eski = sum(w.strip(".,;:!?،؛؟") in ("اكر", "دكل", "دكلدر", "دیكر", "ایتدیكی") for p in toplu for w in p.split())
ok(eski == 0, f"partide eski kef yazımı kalmaz (eğer اگر, değil دگل, diğer دیگر, ettiği ایتدیگی): {eski}")
print("SONUC:", "HEPSI GECTI" if all(B) else f"{B.count(False)} TEST KALDI")
sys.exit(0 if all(B) else 1)
