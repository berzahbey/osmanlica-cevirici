"""Tur LK + HL (29 Kasım 2026, 90 kitabın yeniden çevrilmesinden sonraki çıktı denetimi).
LK: Osmanlıcada Latin ş/ı kalmaz (yabancı dizisine katılmış Türkçe kelime, okunuşu ş/ı ile yazılan yabancı kelime).
HL: hala üç kelime: eksiz hala hâlâ حالا, ek almış ya da adın yanındaki hala akraba خاله (Hayrat); yapay zekânın Hala هاله kaydı uygulanmaz."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ.setdefault("YZ_SOZLUK", "/yok")
from app.engine.transliterator import transliterate_text as T

B = []
LATIN = re.compile(r"[A-Za-zÀ-ÿĞİŞğış]")


def ok(k, ad):
    B.append(bool(k))
    print(("GECTI " if k else "KALDI ") + ad)


def es(latin, osm, ad=None):
    o = T(latin).strip()
    ok(o == osm, ad or f"{latin} -> {osm} (çıkan {o})")


def latinsiz(latin):
    o = T(latin)
    ok(not LATIN.search(o), f"Latin harf kalmaz: {latin} -> {o}")


# LK: Türkçe kelime yabancı dizisini böler; kalan Latin harfi yok
for s in ("Jurisprudence and Constitutional Theory", "Introduction, translation and notes", "a contribution to the history",
          "Keating yaklaştığında, Dominique", "Peter Keating kapıya yaklaştığında Dominique Francon bekliyordu"):
    latinsiz(s)
# Yabancı kitap adı yine okunuşla yazılır (dizi bozulmadı)
latinsiz("Histoire de la philosophie islamique")
ok("یاقلاشدیغنده" in T("Keating yaklaştığında, Dominique"), "yaklaştığında Türkçe kurallarla yazılır")

# HL: hala
es("hala", "حالا"); es("hala da devam ediyor", "حالا ده دوام ایدییور"); es("Ama hala gelmedi.", "اما حالا كلمدی.")
es("Hala sürekli olarak", "حالا سوركلی اولارق")
es("halalar", "خاله‌لر"); es("halaları", "خاله‌لری"); es("halanın", "خاله‌نڭ"); es("halaoğlu", "خاله اوغلی")
ok("خاله" in T("Adeline Hala uzun boyluydu."), "ad + Hala akrabadır (خاله)")
ok("خاله" in T("Tekil Olarak, Hala ve Teyzelerin"), "hala ve teyze akrabadır")

# HL: kırmızı listedeki yapay zekâ kaydı özel ad olarak da uygulanmaz
from app.engine import yz_kayit
yz_kayit._red_yukle()
onceki = dict(yz_kayit.ADLAR)
yz_kayit._uygula({"durum": "onayli", "kelime": "Hala", "koken": "ar", "kok": "hala", "yazilis": "هاله",
                  "model": "nvidia/nvidia/nemotron-3-ultra-550b-a55b"})
ok("hala" not in yz_kayit.ADLAR or yz_kayit.ADLAR["hala"] != "هاله", "Hala هاله kaydı ad tablosuna girmez")
yz_kayit._uygula({"durum": "onayli", "kelime": "Halime", "koken": "ar", "kok": "halime", "yazilis": "حلیمه",
                  "model": "nvidia/nvidia/nemotron-3-ultra-550b-a55b"})
ok(yz_kayit.ADLAR.get("halime") == "حلیمه" or not yz_kayit.guvenilir("nvidia/nvidia/nemotron-3-ultra-550b-a55b"),
   "kırmızı listede olmayan ad kaydı uygulanır (Halime حلیمه)")
yz_kayit.ADLAR.clear(); yz_kayit.ADLAR.update(onceki)

print("SONUC:", "HEPSI GECTI" if all(B) else f"{B.count(False)} TEST KALDI")
sys.exit(0 if all(B) else 1)
