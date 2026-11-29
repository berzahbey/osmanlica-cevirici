"""Tur KK3 (29 Kasım 2026): kırmızı liste özel ad ve Batı okunuşu kayıtlarına da uygulanır; yz_temizle aracı red kaydı işaretler."""
import os, sys, tempfile, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ.setdefault("YZ_SOZLUK", "/yok")
from app.engine import yz_kayit as Y, yabanci

B = []


def ok(k, ad):
    B.append(bool(k)); print(("GECTI " if k else "KALDI ") + ad)


Y._red_yukle()
M = "nvidia/nvidia/nemotron-3-ultra-550b-a55b"
Y._uygula({"durum": "onayli", "kelime": "Hasta", "koken": "ar", "kok": "hasta", "yazilis": "هسته", "model": M})
ok(Y.ADLAR.get("hasta") != "هسته", "Hasta هسته özel ad kaydı uygulanmaz")
Y._uygula({"durum": "onayli", "kelime": "CCLVII", "koken": "la", "kok": "CCLVII", "okunus": "ikiyüzelliyedi", "model": M})
ok(yabanci._TABLO.get("cclvii") != "ikiyüzelliyedi", "Batı okunuşu kırmızı listede: uygulanmaz (büyük harf I)")
Y._uygula({"durum": "onayli", "kelime": "Lessing", "koken": "de", "kok": "Lessing", "okunus": "Lesing", "model": M})
ok(yabanci._TABLO.get("lessing") == "Lesing", "kırmızı listede olmayan Batı okunuşu uygulanır")

d = tempfile.mkdtemp(); yol = os.path.join(d, "yz.tsv")
open(yol, "w", encoding="utf-8").write(
    "# kelime\tkoken\tkok\tyazilis\tokunus\tanlam\tdurum\tmodel\ttarih\n"
    f"Kayaların\tar\tkaya\tكیا\tkaya\tkaya\tonayli\t{M}\t2026-11-26\n"
    f"Halime\tar\thalime\tحلیمه\t\tkişi adı\tonayli\t{M}\t2026-11-26\n")
o = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "yz_temizle.py"), yol],
                   capture_output=True, text=True).stdout
s = open(yol, encoding="utf-8").read()
ok("kirmizi=1" in o and "\tkaya\tكیا\tkaya\tkaya\tred\t" in s and "حلیمه\t\tkişi adı\tonayli" in s, f"yz_temizle: yanlış kayıt red, doğrusu kalır ({o.strip()})")
print("SONUC:", "HEPSI GECTI" if all(B) else f"{B.count(False)} TEST KALDI")
sys.exit(0 if all(B) else 1)
