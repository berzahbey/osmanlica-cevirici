"""Tur KK3 (29 Kasım 2026): yapay zekâ köken dosyasını (yz_sozluk.tsv) denetim sonuçlarıyla temizler.

Kırmızı listedeki (app/data/yz_red.tsv ve verilirse ikinci dosya) kayıtların ve "çoğunluk Türkçe" kuralına (Tur TC) takılan
Arapça/Farsça kayıtların durum alanı "red" yapılır. Kayıt silinmez: kelime bir daha sorulmaz (yeniden_sorulur güvenilir modelde
yalnız eksik Batı adını sorar), red kaydı da çeviriye uygulanmaz (yalnız durum=onayli uygulanır). Dosyanın yedeği .yedek adıyla kalır.

Kullanım (sunucuda, çevirici konteynerinde):
  docker cp tools/yz_temizle.py osmanlica-cevirici:/tmp/ && docker exec osmanlica-cevirici python3 /tmp/yz_temizle.py /data/yz_sozluk.tsv /data/yz_red.tsv
Çıktı: kaç kaydın red yapıldığı (kırmızı liste / Türkçe çoğunluk).
"""
import os, sys, shutil
_KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, _KOK)
sys.path.insert(0, "/app")                # konteynerde: /app/engine, /app/data
os.environ["YZ_SOZLUK"] = "/yok"          # paketteki kayıtlar yüklenmesin; yalnız verilen dosya işlenir
try:
    from app.engine import yz_kayit as Y
    from app.engine.alphabet import turkish_lower
except ImportError:
    from engine import yz_kayit as Y
    from engine.alphabet import turkish_lower

yol = sys.argv[1]
red_dosyalari = [d for d in (os.path.join(_KOK, "app", "data", "yz_red.tsv"), "/app/data/yz_red.tsv") if os.path.exists(d)][:1] + sys.argv[2:]
RED = set()
for d in red_dosyalari:
    if os.path.exists(d):
        for s in open(d, encoding="utf-8"):
            p = s.rstrip("\n").split("\t")
            if len(p) >= 2 and not s.startswith("#"):
                RED.add((turkish_lower(p[0]), Y._rnorm(p[1])))
                RED.add((p[0].lower(), Y._rnorm(p[1])))

satirlar = open(yol, encoding="utf-8").read().split("\n")
kayitlar = []
for s in satirlar:
    if s.startswith("#") or "\t" not in s:
        continue
    p = s.split("\t")
    kayitlar.append(dict(zip(Y.ALANLAR, p + [""] * (len(Y.ALANLAR) - len(p)))))

# Tur TC: çoğunluğu Türkçe diyen kökün Arapça/Farsça kayıtları
Y.KAYIT.clear()
for r in kayitlar:
    if r["kelime"]:
        Y.KAYIT[r["kelime"].lower()] = r
tr_cogunluk = Y._tr_cogunluk()


def red_mi(r):
    if r.get("durum") == "red":
        return None
    k, w = turkish_lower(r.get("kok") or ""), r.get("kelime") or ""
    for anahtar in ((k, Y._rnorm(r.get("yazilis"))), (turkish_lower(w), Y._rnorm(r.get("yazilis"))),
                    (w.lower(), Y._rnorm(r.get("okunus"))), (turkish_lower(w), Y._rnorm(r.get("okunus")))):
        if anahtar[1] and anahtar in RED:
            return "kirmizi"
    if r.get("koken") in ("ar", "fa") and r.get("yazilis") and k in tr_cogunluk:
        return "turkce_cogunluk"
    return None


sayac = {"kirmizi": 0, "turkce_cogunluk": 0}
out = []
for s in satirlar:
    if s.startswith("#") or "\t" not in s:
        out.append(s)
        continue
    p = s.split("\t")
    r = dict(zip(Y.ALANLAR, p + [""] * (len(Y.ALANLAR) - len(p))))
    neden = red_mi(r)
    if neden:
        sayac[neden] += 1
        p = p + [""] * (len(Y.ALANLAR) - len(p))
        p[Y.ALANLAR.index("durum")] = "red"
        s = "\t".join(p)
    out.append(s)

shutil.copy(yol, yol + ".yedek")
tmp = yol + ".yeni"
open(tmp, "w", encoding="utf-8").write("\n".join(out))
os.replace(tmp, yol)
print(f"TEMIZLIK kayit={len(kayitlar)} kirmizi={sayac['kirmizi']} turkce_cogunluk={sayac['turkce_cogunluk']}")
