import streamlit as st
import base64
import math

st.set_page_config(page_title="Kırşehir Koleji Final Simülasyon", page_icon="⚡", layout="wide")

st.title("Kırşehir Koleji Final Simülasyonu ⚡")
st.write("Çalışan güneş paneli, rüzgar türbini, batarya, enerji akışı, gece modu ve akıllı kontrol sistemi")

st.sidebar.header("Kontrol Paneli")

senaryo = st.sidebar.selectbox(
    "Hazır Senaryo",
    ["Normal", "Maksimum Verim", "Gece Modu", "Elektrik Kesintisi", "Yoğun Tüketim"]
)

hava = st.sidebar.selectbox("Hava Durumu", ["Güneşli", "Bulutlu", "Rüzgarlı", "Yağmurlu"])
saat = st.sidebar.slider("Saat", 0, 23, 12)
ruzgar_gucu = st.sidebar.slider("Rüzgar Gücü", 0, 100, 70)
yogunluk = st.sidebar.selectbox("Okul Yoğunluğu", ["Düşük", "Orta", "Yüksek"])
demo_modu = st.sidebar.checkbox("Otomatik Demo Modu", value=False)

uploaded_file = st.sidebar.file_uploader("2D görseli yükle", type=["png", "jpg", "jpeg"])

if senaryo == "Maksimum Verim":
    hava = "Güneşli"
    saat = 13
    ruzgar_gucu = 85
    yogunluk = "Düşük"
elif senaryo == "Gece Modu":
    hava = "Bulutlu"
    saat = 21
    ruzgar_gucu = 60
    yogunluk = "Orta"
elif senaryo == "Elektrik Kesintisi":
    hava = "Rüzgarlı"
    saat = 18
    ruzgar_gucu = 80
    yogunluk = "Orta"
elif senaryo == "Yoğun Tüketim":
    hava = "Bulutlu"
    saat = 14
    ruzgar_gucu = 40
    yogunluk = "Yüksek"

if demo_modu:
    st.info("Demo modu açık. Yarışmada bunu açıp sistemi canlı gösterebilirsin.")

def gunes_katsayisi(saat):
    if saat < 6 or saat > 18:
        return 0
    x = (saat - 6) / 12 * math.pi
    return max(0, math.sin(x))

def hava_gunes_carpani(hava):
    return {
        "Güneşli": 1.0,
        "Bulutlu": 0.45,
        "Rüzgarlı": 0.7,
        "Yağmurlu": 0.2
    }[hava]

def hava_ruzgar_carpani(hava):
    return {
        "Güneşli": 0.5,
        "Bulutlu": 0.65,
        "Rüzgarlı": 1.0,
        "Yağmurlu": 0.8
    }[hava]

def yogunluk_carpani(yogunluk):
    return {
        "Düşük": 0.75,
        "Orta": 1.0,
        "Yüksek": 1.30
    }[yogunluk]

gunes_uretim = round(50 * gunes_katsayisi(saat) * hava_gunes_carpani(hava), 1)
ruzgar_uretim = round((ruzgar_gucu / 100) * 35 * hava_ruzgar_carpani(hava), 1)

temel_tuketim = 30 * yogunluk_carpani(yogunluk)
aydinlatma = 5 if 7 <= saat <= 18 else 14
laboratuvar = 8 if 9 <= saat <= 16 else 3
spor_alani = 6 if 15 <= saat <= 20 else 2
iklimlendirme = {"Güneşli": 8, "Bulutlu": 7, "Rüzgarlı": 6, "Yağmurlu": 7}[hava]
bilgisayar_sinifi = 7 if 8 <= saat <= 15 else 3
guvenlik_sistemi = 3 if saat >= 18 or saat <= 6 else 1

toplam_tuketim = round(
    temel_tuketim + aydinlatma + laboratuvar + spor_alani + iklimlendirme + bilgisayar_sinifi + guvenlik_sistemi, 1
)

toplam_uretim = round(gunes_uretim + ruzgar_uretim, 1)
denge = round(toplam_uretim - toplam_tuketim, 1)

elektrik_kesintisi = senaryo == "Elektrik Kesintisi"

batarya = 72
if denge > 0:
    batarya = min(100, 72 + denge * 0.45)
else:
    batarya = max(8, 72 + denge * 0.35)
batarya = round(batarya, 1)

sebeke = 0 if elektrik_kesintisi else round(max(0, toplam_tuketim - toplam_uretim), 1)
karbon = round(max(0, toplam_uretim) * 0.65, 1)

panel_yuzde = round((gunes_uretim / toplam_uretim) * 100, 1) if toplam_uretim > 0 else 0
ruzgar_yuzde = round((ruzgar_uretim / toplam_uretim) * 100, 1) if toplam_uretim > 0 else 0
verimlilik = round((toplam_uretim / toplam_tuketim) * 100, 1) if toplam_tuketim > 0 else 0

# MALİYET ANALİZİ
elektrik_birim_fiyat = 2.75  # TL/kWh
gunes_kurulum_maliyeti = 180000
ruzgar_kurulum_maliyeti = 220000
batarya_kurulum_maliyeti = 95000
toplam_kurulum_maliyeti = gunes_kurulum_maliyeti + ruzgar_kurulum_maliyeti + batarya_kurulum_maliyeti

gunluk_tuketim_tahmini = toplam_tuketim * 10
gunluk_uretim_tahmini = toplam_uretim * 10

gunluk_normal_elektrik_maliyeti = round(gunluk_tuketim_tahmini * elektrik_birim_fiyat, 1)
gunluk_tasarruf = round(min(gunluk_tuketim_tahmini, gunluk_uretim_tahmini) * elektrik_birim_fiyat, 1)
aylik_tasarruf = round(gunluk_tasarruf * 30, 1)
yillik_tasarruf = round(gunluk_tasarruf * 365, 1)

if yillik_tasarruf > 0:
    amortisman_yili = round(toplam_kurulum_maliyeti / yillik_tasarruf, 1)
else:
    amortisman_yili = 0

panel_aktif = gunes_uretim > 5
turbin_aktif = ruzgar_uretim > 5
akim_aktif = toplam_uretim > 0
gece_modu = saat >= 19 or saat <= 5
isiklar_acik = gece_modu
alarm = (denge < 0 and batarya < 25) or elektrik_kesintisi

if elektrik_kesintisi:
    sistem_yorumu = "Şebeke devre dışı. Kırşehir Koleji kritik yükleri batarya ve yenilenebilir kaynaklarla çalıştırıyor."
    risk = "Kritik durum - yedek enerji yönetimi aktif."
elif denge > 20:
    sistem_yorumu = "Kırşehir Koleji kendi enerjisini tamamen üretiyor ve fazla enerjiyi depoluyor."
    risk = "Risk yok - sistem optimum çalışıyor."
elif denge > 0:
    sistem_yorumu = "Enerji dengesi iyi, sistem stabil çalışıyor."
    risk = "Düşük risk - sistem dengeli."
else:
    sistem_yorumu = "Enerji üretimi yetersiz, sistem şebeke desteğine ihtiyaç duyuyor."
    risk = "Orta/Yüksek risk - enerji açığı oluşuyor."

if uploaded_file is None:
    st.warning("Soldan 2D görseli yükle.")
    st.stop()

img_base64 = base64.b64encode(uploaded_file.read()).decode()

arka_plan = "#0f172a" if gece_modu else "#ffffff"
kart_arka = "#111827" if gece_modu else "#f7fbff"
yazi = "#f8fafc" if gece_modu else "#111111"
ince = "#334155" if gece_modu else "#dbe7f2"
sahne_opaklik = "0.88" if gece_modu else "1"

html = f"""
<style>
.wrap {{
    width: 100%;
    max-width: 1300px;
    margin: auto;
    font-family: Arial, sans-serif;
    color: {yazi};
}}

.scene {{
    position: relative;
    width: 100%;
    background: {arka_plan};
    border-radius: 22px;
    padding: 16px;
}}

.bg {{
    width: 100%;
    border-radius: 22px;
    box-shadow: 0 10px 35px rgba(0,0,0,0.18);
    opacity: {sahne_opaklik};
}}

.marker {{
    position: absolute;
    transform: translate(-50%, -50%);
    z-index: 10;
}}

.panel-ring {{
    width: 48px;
    height: 48px;
    border: 5px solid #ffcc00;
    border-top: 5px solid transparent;
    border-radius: 50%;
    box-shadow: 0 0 20px rgba(255,204,0,0.9);
}}

.panel-spin {{
    animation: panelspin 1.0s linear infinite;
}}

@keyframes panelspin {{
    from {{ transform: translate(-50%, -50%) rotate(0deg); }}
    to {{ transform: translate(-50%, -50%) rotate(360deg); }}
}}

.sun {{
    font-size: 42px;
    animation: sunpulse 1.1s infinite alternate;
}}

@keyframes sunpulse {{
    from {{
        transform: translate(-50%, -50%) scale(1.0);
        filter: drop-shadow(0 0 6px #ffd54f);
    }}
    to {{
        transform: translate(-50%, -50%) scale(1.18);
        filter: drop-shadow(0 0 22px #ff9800);
    }}
}}

.turbine {{
    font-size: 52px;
    color: #22c55e;
    text-shadow: 0 0 12px rgba(34,197,94,0.5);
}}

.turbine-spin {{
    animation: turbinespin 0.7s linear infinite;
}}

@keyframes turbinespin {{
    from {{ transform: translate(-50%, -50%) rotate(0deg); }}
    to {{ transform: translate(-50%, -50%) rotate(360deg); }}
}}

.flow {{
    position: absolute;
    height: 5px;
    border-radius: 10px;
    background: linear-gradient(90deg, #00c6ff, #0072ff, #00c6ff);
    background-size: 200% 100%;
    opacity: 0.9;
    z-index: 8;
}}

.flow-on {{
    animation: flowmove 1s linear infinite;
}}

@keyframes flowmove {{
    from {{ background-position: 0% 0%; }}
    to {{ background-position: 200% 0%; }}
}}

.battery-box {{
    position: absolute;
    top: 56%;
    left: 78%;
    width: 54px;
    height: 110px;
    border: 4px solid #00c853;
    border-radius: 10px;
    background: rgba(255,255,255,0.75);
    overflow: hidden;
    z-index: 11;
}}

.battery-cap {{
    position: absolute;
    top: -10px;
    left: 15px;
    width: 20px;
    height: 10px;
    background: #00c853;
    border-radius: 4px 4px 0 0;
}}

.battery-fill {{
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
    height: {batarya}%;
    background: linear-gradient(to top, #00c853, #69f0ae);
    animation: batterypulse 1.5s infinite alternate;
}}

@keyframes batterypulse {{
    from {{ filter: brightness(1); }}
    to {{ filter: brightness(1.18); }}
}}

.light {{
    position: absolute;
    width: 18px;
    height: 18px;
    background: #fff59d;
    border-radius: 50%;
    box-shadow: 0 0 18px #fff176, 0 0 30px #ffee58;
    z-index: 12;
    animation: lightpulse 1.4s infinite alternate;
}}

@keyframes lightpulse {{
    from {{ transform: scale(0.95); opacity: 0.75; }}
    to {{ transform: scale(1.1); opacity: 1; }}
}}

.alarm {{
    position: absolute;
    top: 8%;
    left: 88%;
    padding: 10px 16px;
    background: #ef4444;
    color: white;
    border-radius: 14px;
    font-weight: bold;
    box-shadow: 0 0 20px rgba(239,68,68,0.7);
    z-index: 20;
    animation: alarmblink 1s infinite;
}}

@keyframes alarmblink {{
    0% {{ opacity: 1; }}
    50% {{ opacity: 0.35; }}
    100% {{ opacity: 1; }}
}}

.label {{
    position: absolute;
    background: rgba(255,255,255,0.95);
    padding: 6px 10px;
    border-radius: 12px;
    font-size: 13px;
    font-weight: bold;
    box-shadow: 0 4px 14px rgba(0,0,0,0.10);
    z-index: 12;
}}

.school-name {{
    position: absolute;
    top: 67%;
    left: 50%;
    transform: translate(-50%, -50%);
    font-size: 30px;
    font-weight: bold;
    background: rgba(255,255,255,0.96);
    padding: 10px 18px;
    border-radius: 14px;
    z-index: 15;
    box-shadow: 0 6px 16px rgba(0,0,0,0.12);
}}

.cards {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 14px;
    margin-top: 18px;
}}

.card {{
    background: {kart_arka};
    border: 1px solid {ince};
    border-radius: 16px;
    padding: 16px;
    box-shadow: 0 5px 14px rgba(0,0,0,0.10);
    text-align: center;
}}

.card h4 {{
    margin: 0;
    font-size: 16px;
    color: {yazi};
}}

.card p {{
    margin: 10px 0 0 0;
    font-size: 28px;
    font-weight: bold;
    color: {yazi};
}}

.info {{
    margin-top: 20px;
    background: {kart_arka};
    border: 1px solid {ince};
    border-radius: 16px;
    padding: 22px;
    line-height: 1.8;
}}

.info h3, .info h4 {{
    margin-top: 0;
    color: {yazi};
}}

.info p {{
    color: {yazi};
}}

.info hr {{
    border: none;
    border-top: 1px solid {ince};
    margin: 14px 0;
}}

@media (max-width: 1000px) {{
    .cards {{
        grid-template-columns: repeat(2, 1fr);
    }}
}}
</style>

<div class="wrap">
    <div class="scene">
        <img class="bg" src="data:image/png;base64,{img_base64}" />

        <div class="marker panel-ring {'panel-spin' if panel_aktif else ''}" style="top: 18%; left: 20.5%;"></div>
        <div class="marker panel-ring {'panel-spin' if panel_aktif else ''}" style="top: 9.5%; left: 49.5%;"></div>

        <div class="marker sun" style="top: 18%; left: 20.5%;">☀️</div>
        <div class="marker sun" style="top: 9.5%; left: 49.5%;">☀️</div>

        <div class="marker turbine {'turbine-spin' if turbin_aktif else ''}" style="top: 38%; left: 5%;">✳️</div>
        <div class="marker turbine {'turbine-spin' if turbin_aktif else ''}" style="top: 29%; left: 84%;">✳️</div>

        <div class="flow {'flow-on' if akim_aktif else ''}" style="top: 40%; left: 10%; width: 18%;"></div>
        <div class="flow {'flow-on' if akim_aktif else ''}" style="top: 28%; left: 28%; width: 16%;"></div>
        <div class="flow {'flow-on' if akim_aktif else ''}" style="top: 40%; left: 53%; width: 28%;"></div>

        <div class="battery-box">
            <div class="battery-cap"></div>
            <div class="battery-fill"></div>
        </div>

        {"<div class='light' style='top: 43%; left: 40%;'></div>" if isiklar_acik else ""}
        {"<div class='light' style='top: 33%; left: 52%;'></div>" if isiklar_acik else ""}
        {"<div class='light' style='top: 60%; left: 50%;'></div>" if isiklar_acik else ""}
        {"<div class='light' style='top: 58%; left: 69%;'></div>" if isiklar_acik else ""}

        {"<div class='alarm'>ALARM / KRİTİK MOD</div>" if alarm else ""}

        <div class="school-name">KIRŞEHİR KOLEJİ</div>

        <div class="label" style="top: 13%; left: 11%;">Sol Panel</div>
        <div class="label" style="top: 4%; left: 57%;">Çatı Paneli</div>
        <div class="label" style="top: 21%; left: 91%;">Türbin</div>
        <div class="label" style="top: 49%; left: 80%;">Batarya</div>
        {"<div class='label' style='top: 65%; left: 46%;'>Gece Aydınlatması Aktif</div>" if isiklar_acik else ""}
    </div>

    <div class="cards">
        <div class="card">
            <h4>Güneş Üretimi</h4>
            <p>{gunes_uretim} kW</p>
        </div>
        <div class="card">
            <h4>Rüzgar Üretimi</h4>
            <p>{ruzgar_uretim} kW</p>
        </div>
        <div class="card">
            <h4>Batarya</h4>
            <p>%{batarya}</p>
        </div>
        <div class="card">
            <h4>Şebeke</h4>
            <p>{sebeke} kW</p>
        </div>
        <div class="card">
            <h4>Karbon Tasarrufu</h4>
            <p>{karbon}</p>
        </div>
    </div>

    <div class="info">
        <h3>Detaylı Sistem Analizi</h3>

        <p><b>Toplam üretim:</b> {toplam_uretim} kW</p>
        <p><b>Toplam tüketim:</b> {toplam_tuketim} kW</p>
        <p><b>Enerji dengesi:</b> {denge} kW</p>

        <hr>

        <p><b>Güneş paneli katkısı:</b> %{panel_yuzde}</p>
        <p><b>Rüzgar türbini katkısı:</b> %{ruzgar_yuzde}</p>
        <p><b>Sistem verimliliği:</b> %{verimlilik}</p>

        <hr>

        <p><b>Batarya doluluk seviyesi:</b> %{batarya}</p>
        <p><b>Şebeke bağımlılığı:</b> {sebeke} kW</p>
        <p><b>Karbon tasarrufu:</b> {karbon} kg CO₂</p>

        <hr>

        <p><b>Aydınlatma tüketimi:</b> {aydinlatma} kW</p>
        <p><b>Laboratuvar tüketimi:</b> {laboratuvar} kW</p>
        <p><b>Spor alanı tüketimi:</b> {spor_alani} kW</p>
        <p><b>İklimlendirme tüketimi:</b> {iklimlendirme} kW</p>
        <p><b>Bilgisayar sınıfı tüketimi:</b> {bilgisayar_sinifi} kW</p>
        <p><b>Güvenlik sistemleri:</b> {guvenlik_sistemi} kW</p>

        <hr>

        <h4>Maliyet Analizi</h4>
        <p><b>Güneş paneli kurulum maliyeti:</b> {gunes_kurulum_maliyeti:,} TL</p>
        <p><b>Rüzgar türbini kurulum maliyeti:</b> {ruzgar_kurulum_maliyeti:,} TL</p>
        <p><b>Batarya sistemi maliyeti:</b> {batarya_kurulum_maliyeti:,} TL</p>
        <p><b>Toplam kurulum maliyeti:</b> {toplam_kurulum_maliyeti:,} TL</p>
        <p><b>Günlük normal elektrik gideri:</b> {gunluk_normal_elektrik_maliyeti} TL</p>
        <p><b>Günlük tasarruf:</b> {gunluk_tasarruf} TL</p>
        <p><b>Aylık tasarruf:</b> {aylik_tasarruf} TL</p>
        <p><b>Yıllık tasarruf:</b> {yillik_tasarruf} TL</p>
        <p><b>Kendini amorti etme süresi:</b> {amortisman_yili} yıl</p>

        <hr>

        <h4>Akıllı Sistem Yorumu</h4>
        <p>{sistem_yorumu}</p>

        <h4>Risk Analizi</h4>
        <p>{risk}</p>

        <h4>Sunum Cümlesi</h4>
        <p>Bu proje, Kırşehir Koleji için yenilenebilir enerjiyle çalışan akıllı okul sisteminin dijital simülasyonudur.</p>
    </div>
</div>
"""

st.components.v1.html(html, height=2100, scrolling=True)

if alarm:
    st.error("Sistem alarm modunda. Jüride bunu özellikle elektrik kesintisi senaryosunda gösterebilirsin.")
elif gece_modu:
    st.info("Gece modu aktif. Okul ışıkları ve güvenlik sistemleri devrede.")
else:
    st.success("Sistem normal çalışıyor.")