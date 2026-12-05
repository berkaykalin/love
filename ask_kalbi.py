import math
import random
import tkinter as tk
import tkinter.font as tkfont

#ayarlar
GENISLIK, YUKSEKLIK = 900, 800
ARKA_PLAN = "#000000"
OLCEK = 22                  # kalbin buyuklugu
KURULUM_SURESI = 13         # kalbin dolma suresi (saniye)
SATIR_ARALIGI = 17          # satirlar arasi mesafe
BOSLUK = 7                  # kelimeler arasi en az bosluk
PUNTOLAR = (8, 9, 9, 10, 10, 11)

KIRMIZILAR = ["#ff1f1f", "#e01616", "#ff3b3b", "#d41414", "#ff5252", "#c91212"]
PARLAMA = "#ffffff"         # kelime belirirken / parildarken gecen parlak beyaz
HALE = "#ffc4c4"            # beyaz parlamanin etrafindaki isik hilesi

DERINLIK_1 = 2              # 3D kalinlik katmanlari
DERINLIK_2 = 4
SALINIM_HIZI = 0.03         # 3D  hizi

KELIMELER = [
    "Seni seviyorum", "Seni çok seviyorum", "Sana aşığım", "Aşkım",
    "Canım benim", "Kalbimdesin", "Seni özledim", "Hayatımsın",
    "Sensiz olmaz", "Bir tanemsin", "Gönlümdesin", "Seni sevdim",
    "Sevgilim", "Güzelim", "Ruhum", "Nefesim", "Dünyamsın", "Sen benimsin",
    "Seni seviyorum canım", "Aşk olsun", "Sonsuza dek", "Hep seninle",
    "Yanımda ol", "Seni bekliyorum", "Kalbim seninle", "Gözümün nuru",
    "İyi ki varsın", "Sana ihtiyacım var", "Sen her şeyimsin",
    "Seni düşünüyorum", "Sana kurban", "Ömrüm", "Yârim", "Meleğim", "Tatlım",
    "Biriciğim", "Canımın içi", "Sevdam", "Gül yüzlüm", "Gönül sultanım",
    "Senden vazgeçmem", "Kalbimin sahibi", "Seni hiç bırakmam",
    "Sen benim hayatımsın", "Seni özlüyorum", "Sana bayılıyorum",
    "Hayatımın aşkı", "Yıldızım", "Güneşim", "Ay parçam", "Sevgi pınarım",
    "Gönlümün efendisi", "Sevgili", "Kalbim senin", "Seni sevmek güzel",
    "Sevdiğim", "Aşkımsın", "Gönül verdim", "Sana sarılmak", "Seni çok özledim",
    "Sevgimsin", "Cananım", "Gülüşün yeter", "Kalbimin kraliçesi",
    "Seni seviyorum hayatım", "Aşk dolu", "Seninleyim", "Yüreğimsin",
    "Mutluluğum", "Sen varsın", "Seni seviyorum aşkım",
]

MERKEZ_X = GENISLIK / 2
MERKEZ_Y = YUKSEKLIK / 2
KUTU_YUKSEKLIK = 15
KOYU_KIRMIZI = "#2a0404"


def hex_rgb(h):
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def karistir(a, b, t):
    """a rengi ile b rengini t oraninda karistirir (0..1)."""
    t = max(0.0, min(1.0, t))
    ra, ga, ba = hex_rgb(a)
    rb, gb, bb = hex_rgb(b)
    return "#%02x%02x%02x" % (
        int(ra + (rb - ra) * t),
        int(ga + (gb - ga) * t),
        int(ba + (bb - ba) * t),
    )


def kalp_cercevesi(adet=600):
    """Kalbin dis cizgisini nokta nokta uretir."""
    nokta = []
    for i in range(adet):
        t = 2 * math.pi * i / adet
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        nokta.append((MERKEZ_X + x * OLCEK, MERKEZ_Y - (y + 2.5) * OLCEK))
    return nokta


def tarama_araliklari(cerceve):
    """Her yatay cizgi icin kalbin icinde kalan [sol, sag] araliklarini bulur."""
    ys = [p[1] for p in cerceve]
    y_min, y_max = int(min(ys)) - 1, int(max(ys)) + 2
    araliklar = {}
    n = len(cerceve)
    for y in range(y_min, y_max + 1):
        kesisim = []
        for i in range(n):
            x1, y1 = cerceve[i]
            x2, y2 = cerceve[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                kesisim.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        kesisim.sort()
        araliklar[y] = [(kesisim[j], kesisim[j + 1]) for j in range(0, len(kesisim) - 1, 2)]
    return araliklar, y_min, y_max


def isik_hesapla(x, y, derinlik):
    """3D etkisi: kalp yastik gibi sisiyor, sol ustten isik geliyor."""
    yukseklik = min(1.0, derinlik / 140)                      # kenar koyu, ic parlak
    parilti = 0
    for lx, ly in ((MERKEZ_X - 190, MERKEZ_Y - 150), (MERKEZ_X - 150, MERKEZ_Y + 20)):
        parilti = max(parilti, math.exp(-(math.hypot(x - lx, y - ly) / 130) ** 2))
    return max(0.0, min(1.0, 0.58 + 0.27 * yukseklik + 0.35 * parilti)), parilti


def kalbi_doldur(olc):
    """
    Kalbi satir satir kelimelerle doldurur. Her satir kalbin iki kenarina
    tam oturacak sekilde yayilir, bu yuzden sol ve sag taraf simetrik olur.
    olc(metin, punto) -> kelimenin piksel genisligi
    Dondurur: sirayla belirecek kelimelerin listesi (once kenar, sonra ic).
    """
    cerceve = kalp_cercevesi()
    araliklar, y_min, y_max = tarama_araliklari(cerceve)
    kisalar = sorted(KELIMELER, key=len)[:8]

    def satir_araliklari(ry):
        y0, ym, y1 = int(ry - KUTU_YUKSEKLIK / 2), int(ry), int(ry + KUTU_YUKSEKLIK / 2)
        sonuc = []
        for a, b in araliklar.get(ym, []):
            sol, sag = a, b
            for yy in (y0, y1):
                esles = [(c, d) for c, d in araliklar.get(yy, []) if c < sag and d > sol]
                if not esles:
                    sol, sag = 1, 0
                    break
                sol = max(sol, esles[0][0])
                sag = min(sag, esles[0][1])
            if sag - sol > 30:
                sonuc.append((sol + 3, sag - 3))
        return sonuc

    kelimeler = []
    ry = y_min + 9
    while ry < y_max - 6:
        for sol, sag in satir_araliklari(ry):
            bos = sag - sol
            secilen = []
            kullanilan = 0
            while True:
                kalan = bos - kullanilan - BOSLUK * len(secilen)
                adaylar = []
                for m in random.sample(KELIMELER, 10) + kisalar:
                    p = random.choice(PUNTOLAR)
                    w = olc(m, p)
                    if w <= kalan:
                        adaylar.append((m, p, w))
                if not adaylar:
                    break
                if kalan < 160:
                    secim = max(adaylar, key=lambda a: a[2])   # kalan boslugu doldur
                else:
                    secim = random.choice(adaylar)
                secilen.append(secim)
                kullanilan += secim[2]
            if not secilen:
                continue
            n = len(secilen)
            if n == 1:
                bosluk = 0
            else:
                bosluk = min(24, (bos - kullanilan) / (n - 1))   # iki kenara yasla
            toplam = kullanilan + bosluk * (n - 1)
            x = sol + (bos - toplam) / 2
            for metin, punto, w in secilen:
                kelimeler.append({"x": x + w / 2, "y": ry, "metin": metin, "punto": punto})
                x += w + bosluk
        ry += SATIR_ARALIGI

    # Siralama + 3D isik
    for k in kelimeler:
        derinlik = min(math.hypot(k["x"] - px, k["y"] - py) for px, py in cerceve[::3])
        aci = math.atan2(k["x"] - MERKEZ_X, -(k["y"] - MERKEZ_Y)) % (2 * math.pi)
        k["anahtar"] = (int(derinlik // 30), aci)
        k["isik"], k["parilti"] = isik_hesapla(k["x"], k["y"], derinlik)
    kelimeler.sort(key=lambda k: k["anahtar"])
    return kelimeler


class Sahne:
    def __init__(self, kok):
        self.kok = kok
        kok.title("Aşk Kalbi")
        kok.resizable(False, False)
        self.cv = tk.Canvas(kok, width=GENISLIK, height=YUKSEKLIK,
                            bg=ARKA_PLAN, highlightthickness=0)
        self.cv.pack()
        aileler = set(tkfont.families())
        self.font = next((f for f in ("Segoe UI", "Arial", "Helvetica") if f in aileler), "TkDefaultFont")
        self.fontlar = {}
        kok.bind("<Escape>", lambda e: kok.destroy())
        kok.bind("<space>", lambda e: self.yenile())
        self.yenile()
        self.dongu()

    def olc(self, metin, punto):
        if punto not in self.fontlar:
            self.fontlar[punto] = tkfont.Font(family=self.font, size=punto, weight="bold")
        return self.fontlar[punto].measure(metin)

    def yenile(self):
        self.cv.delete("all")
        self.kare = 0
        self.sonraki = 0
        self.aktif = {}
        self.gorunenler = []

        liste = kalbi_doldur(self.olc)
        aralik = KURULUM_SURESI * 60 / max(1, len(liste))
        self.kelimeler = []
        for i, k in enumerate(liste):
            renk = karistir(KOYU_KIRMIZI, random.choice(KIRMIZILAR), k["isik"])
            renk = karistir(renk, "#ff9a9a", 0.55 * max(0.0, k["parilti"] - 0.35))
            self.kelimeler.append({
                "k": k, "zaman": int(i * aralik), "renk": renk,
                "arka1": karistir(ARKA_PLAN, renk, 0.42),
                "arka2": karistir(ARKA_PLAN, renk, 0.20),
            })

        def yarat(anahtar, punto_ek=0, renk=ARKA_PLAN):
            for kelime in self.kelimeler:
                k = kelime["k"]
                kelime[anahtar] = self.cv.create_text(
                    k["x"], k["y"], text=k["metin"], fill=renk,
                    font=(self.font, k["punto"] + punto_ek, "bold"), state=tk.HIDDEN)
        yarat("id_arka2")
        yarat("id_arka1")
        yarat("id_hale", 3)
        yarat("id_on")

    def parlat(self, kelime, sure=40):
        self.aktif[id(kelime)] = (kelime, self.kare, sure)

    def guncelle(self):
        self.kare += 1
        k = self.kare

        # siradaki kelimeleri goster
        while self.sonraki < len(self.kelimeler) and self.kelimeler[self.sonraki]["zaman"] <= k:
            kelime = self.kelimeler[self.sonraki]
            for anahtar in ("id_arka2", "id_arka1", "id_hale", "id_on"):
                self.cv.itemconfig(kelime[anahtar], state=tk.NORMAL)
            self.cv.itemconfig(kelime["id_arka1"], fill=kelime["arka1"])
            self.cv.itemconfig(kelime["id_arka2"], fill=kelime["arka2"])
            self.gorunenler.append(kelime)
            self.parlat(kelime, 36)
            self.sonraki += 1

        # kalp dolarken ve doldugunda rastgele kelimeler parildasin
        if k > 40 and k % 4 == 0 and self.gorunenler:
            self.parlat(random.choice(self.gorunenler), random.randint(40, 70))

        # parlama: once saf beyaz kalir, sonra yavasca kirmiziya doner
        biten = []
        for anahtar, (kelime, baslangic, sure) in self.aktif.items():
            t = (k - baslangic) / sure
            if t >= 1:
                self.cv.itemconfig(kelime["id_on"], fill=kelime["renk"])
                self.cv.itemconfig(kelime["id_hale"], fill=ARKA_PLAN)
                biten.append(anahtar)
            else:
                gecis = max(0.0, (t - 0.25) / 0.75) ** 0.7
                self.cv.itemconfig(kelime["id_on"], fill=karistir(PARLAMA, kelime["renk"], gecis))
                self.cv.itemconfig(kelime["id_hale"], fill=karistir(ARKA_PLAN, HALE, 0.8 * (1 - t) ** 1.5))
        for anahtar in biten:
            del self.aktif[anahtar]

        # 3D salinim: arka katmanlar kayarak kalbe kalinlik verir
        if SALINIM_HIZI:
            s = math.sin(k * SALINIM_HIZI)
            for kelime in self.gorunenler:
                x, y = kelime["k"]["x"], kelime["k"]["y"]
                for anahtar, d in (("id_arka1", DERINLIK_1), ("id_arka2", DERINLIK_2)):
                    self.cv.coords(kelime[anahtar], x + d * (0.9 + 0.9 * s), y + d * 0.8)

    def dongu(self):
        self.guncelle()
        self.kok.after(16, self.dongu)


if __name__ == "__main__":
    pencere = tk.Tk()
    Sahne(pencere)
    pencere.mainloop()