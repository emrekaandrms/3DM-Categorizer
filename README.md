# 💎 3DM Mücevher Kategorileme Sistemi

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)](https://www.microsoft.com/windows)

Modern yapay zeka destekli **3DM dosya etiketleme ve kategorileme sistemi**. Rhino 3D mücevher modellerini otomatik olarak analiz eder, kategorize eder ve akıllı etiketlerle adlandırır.

![Demo](https://img.shields.io/badge/Status-Production%20Ready-success)

## 🌟 Özellikler

- ✅ **Yapay Zeka Destekli Analiz**: LLaVA-Llama3 modeli ile görüntü tanıma
- ✅ **Otomatik Kategorileme**: Yüzük, Kolye, Küpe, Kolye Ucu, Bileklik
- ✅ **Akıllı Etiketleme**: Taş türü, şekil, figür, hayvan, metal, tarz tespiti
- ✅ **Modern GUI**: CustomTkinter ile kullanıcı dostu arayüz
- ✅ **Toplu İşlem**: Binlerce dosyayı aynı anda işleme
- ✅ **İstatistik Raporları**: Detaylı kategori dağılımı ve grafikler
- ✅ **CSV Loglama**: Tüm işlemlerin kayıt altına alınması
- ✅ **Dry-Run Modu**: Test için güvenli önizleme
- ✅ **Çok Dilli Destek**: İngilizce ve Türkçe etiketler

## 📸 Ekran Görüntüleri

### Ana Arayüz
```
┌─────────────────────────────────────────┐
│   💎 3DM Mücevher Etiketleme Sistemi   │
├─────────────────────────────────────────┤
│ Kaynak Klasör: [________________] [Gözat]│
│ ℹ️  Dosyalar yerinde etiketlenir         │
├─────────────────────────────────────────┤
│ Ollama Ayarları:                        │
│ URL: localhost:11434  Model: llava:34b │
│                        [Test Bağlantı]  │
├─────────────────────────────────────────┤
│ İlerleme: ████████████░░░░  75%        │
│ 750/1000 dosya işlendi                 │
├─────────────────────────────────────────┤
│ [🏷️ Etiketlemeyi Başlat] [Durdur]     │
│              [İstatistikler]            │
└─────────────────────────────────────────┘
```

## 🚀 Kurulum

### Sistem Gereksinimleri

| Gereksinim | Minimum | Önerilen |
|-----------|---------|----------|
| İşletim Sistemi | Windows 10 64-bit | Windows 11 |
| Python | 3.8+ | 3.11+ |
| RAM | 8 GB | 16 GB |
| Disk Alanı | 2 GB | 10 GB (SSD) |
| GPU | - | CUDA destekli |

### Gerekli Yazılımlar

1. **Python 3.8+**
   ```bash
   # İndir: https://www.python.org/downloads/
   # Kurulumda "Add Python to PATH" seçeneğini işaretle
   ```

2. **Ollama**
   ```bash
   # İndir: https://ollama.ai/
   # Kurulum sonrası:
   ollama pull llava:34b-v1.6-q8_0
   ```

### Hızlı Kurulum

```bash
# 1. Repoyu klonla
git clone https://github.com/emrekaandrms/3DM-Categorizer.git
cd 3DM-Categorizer

# 2. Bağımlılıkları yükle (Windows)
install_and_run.bat

# Veya manuel:
pip install -r requirements.txt
python main.py
```

## 📖 Kullanım

### Başlangıç

1. **Ollama'yı Başlat**
   ```bash
   ollama serve
   ```

2. **Uygulamayı Çalıştır**
   ```bash
   python main.py
   # veya
   install_and_run.bat
   ```

3. **Bağlantıyı Test Et**
   - Arayüzde "Test Bağlantı" butonuna tıkla
   - Başarılı mesajı görmelisin

### Dosya İşleme

1. **Kaynak Klasör Seç**: 3DM dosyalarının bulunduğu klasörü seç
2. **Dry-Run Kontrolü**: İlk deneme için "Dry-Run" seçeneğini aktif tut
3. **Başlat**: "🏷️ Etiketlemeyi Başlat" butonuna tıkla
4. **İzle**: İlerleme çubuğu ve log alanından süreci takip et
5. **Sonuçlar**: İşlem bitince "İstatistikler" ile raporu incele

### Dosya Adlandırma Formatı

**Önce:**
```
model_001.3dm
design_v2.3dm
```

**Sonra:**
```
model_001_KolyeUcu_StJudas_hacli_gumus.3dm
design_v2_Yuzuk_elmas_kalpli_altin.3dm
```

Format: `[orijinal_isim]_[kategori]_[etiket1]_[etiket2]_[etiket3].3dm`

## 🏷️ Kategoriler ve Etiketler

### Ana Kategoriler

| Kategori | Açıklama |
|----------|----------|
| **Yüzük** | Tüm yüzük tipleri |
| **Kolye** | Zincirli tam kolyeler |
| **Küpe** | Tüm küpe modelleri |
| **Kolye Ucu** | Uç/charm'lar |
| **Bileklik** | Tüm bileklikler |

### Etiket Kategorileri

#### 🔹 Taş Özellikleri
`taslı` `elmas` `zümrüt` `safir` `yakut` `inci` `kristal` `ametist`

#### 🔸 Şekil ve Desenler
`kalpli` `yuvarlak` `kare` `oval` `damla` `yıldız` `çiçek` `yaprak`

#### ✝️ Figürler ve Semboller
`melek` `StJudas` `Meryem` `İsa` `haç` `haçlı` `nazar` `anahtar` `kilit`

#### 🦁 Hayvanlar
`kedi` `köpek` `kartal` `panter` `aslan` `fil` `kelebek` `balık` `kuş`

#### 🥇 Metaller
`altın` `gümüş` `platin` `rose` `bronz`

#### 🎨 Tarzlar
`vintage` `modern` `klasik` `etnik` `minimalist` `gotik`

#### 🌀 Özel Desenler
`örgülü` `zincirli` `spiral` `geometrik` `çizgili` `noktalı`

## 📊 CSV Log Formatı

Her işlem detaylı olarak CSV dosyasına kaydedilir:

| Alan | Açıklama |
|------|----------|
| `original_path` | Orijinal dosya yolu |
| `new_path` | Yeni dosya yolu |
| `original_name` | Orijinal dosya adı |
| `new_name` | Yeni dosya adı |
| `category` | Tespit edilen kategori |
| `tags_en` | İngilizce etiketler |
| `tags_tr` | Türkçe etiketler |
| `confidence` | Güven skoru (0-100%) |
| `flag` | Durum bayrağı (ok/low_conf) |
| `timestamp` | İşlem zamanı |

Örnek CSV:
```csv
original_path,new_path,original_name,new_name,category,tags_en,tags_tr,confidence,flag,timestamp
C:\models\old.3dm,C:\models\new.3dm,old.3dm,old_KolyeUcu_cross_silver_gemstone.3dm,Kolye Ucu,cross|silver|gemstone,hacli|gumus|tasli,95,ok,2025-09-30 14:23:45
```

## 🔧 Yapılandırma

### Ollama Ayarları

`main.py` içinde varsayılan ayarlar:
```python
ollama_url = "http://localhost:11434"
model_name = "llava:34b-v1.6-q8_0"
```

### Analiz Parametreleri

`llava_analyzer.py` içinde AI parametreleri:
```python
"temperature": 0.3,      # Düşük = daha tutarlı
"top_p": 0.9,            # Çeşitlilik
"top_k": 40,             # Seçenek sayısı
"repeat_penalty": 1.2,   # Tekrar önleme
"num_predict": 200,      # Maksimum token
```

## 📁 Proje Yapısı

```
3DM-Categorizer/
├── main.py                    # Ana uygulama ve GUI
├── llava_analyzer.py         # AI analiz motoru
├── thumbnail_extractor.py    # 3DM'den thumbnail çıkarma
├── stats_window.py           # İstatistik penceresi
├── vocab_utils.py            # Çeviri yardımcıları
├── vocab.csv                 # İngilizce-Türkçe kelime çevirileri
├── requirements.txt          # Python bağımlılıkları
├── install_and_run.bat       # Windows kurulum scripti
├── build_exe.py              # EXE builder
├── README.md                 # Bu dosya
└── README_WINDOWS.md         # Windows detaylı kılavuz
```

## 🛠️ Geliştirme

### Bağımlılıklar

```
customtkinter==5.2.2     # Modern GUI
pillow>=10.0.0           # Görüntü işleme
requests>=2.31.0         # HTTP istekleri
rhino3dm>=8.17.0         # 3DM dosya okuma
matplotlib>=3.7.0        # Grafik çizimi
darkdetect>=0.8.0        # Tema algılama
rhinoinside>=0.8.2       # Rhino entegrasyonu
comtypes>=1.4.0          # COM desteği
pywin32>=306             # Windows API
googletrans==4.0.0-rc1   # Çeviri
```

### Test Etme

```bash
# Bağlantı testi
python -c "from llava_analyzer import LlavaAnalyzer; a = LlavaAnalyzer(); print(a.test_connection())"

# Thumbnail testi
python test_thumbnail.py

# GUI testi
python test_app.py
```

### EXE Oluşturma

```bash
python build_exe.py
# Çıktı: dist/3DM_Kategorileme_Sistemi.exe
```

## 🐛 Sorun Giderme

### Yaygın Hatalar

**❌ "Python bulunamadı"**
```bash
# Çözüm: Python'ı PATH'e ekle
python --version  # Test et
```

**❌ "Ollama bağlantısı başarısız"**
```bash
# Çözüm: Ollama'yı başlat
ollama serve
# Başka terminalde:
ollama list  # Modelleri kontrol et
```

**❌ "Model bulunamadı"**
```bash
# Çözüm: Modeli indir
ollama pull llava:34b-v1.6-q8_0
```

**❌ "Thumbnail çıkarılamadı"**
- 3DM dosyasının bozuk olmadığını kontrol et
- Dosya izinlerini kontrol et
- Rhino ile dosyayı açmayı dene

**❌ "Bellek yetersiz"**
- Daha küçük batch'ler halinde işle
- Diğer uygulamaları kapat
- Swap/sanal belleği artır

## 📈 Performans

### Benchmark Sonuçları

| Dosya Sayısı | Süre | RAM Kullanımı |
|--------------|------|---------------|
| 100 dosya | ~5 dk | ~2 GB |
| 1,000 dosya | ~45 dk | ~4 GB |
| 10,000 dosya | ~7 saat | ~8 GB |
| 130,000 dosya | ~4 gün | ~16 GB |

*Test ortamı: Intel i7, 16GB RAM, SSD, RTX 3060*

### Optimizasyon İpuçları

- ✅ SSD kullan (10x hız artışı)
- ✅ GPU'lu sistem tercih et (3x hız artışı)
- ✅ 10K'lık batch'ler halinde işle
- ✅ Kaynak ve hedef aynı diskte olsun
- ✅ Dry-run ile önce test et

## 🤝 Katkıda Bulunma

Katkılar memnuniyetle karşılanır! Lütfen şu adımları izleyin:

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit yapın (`git commit -m 'feat: Add amazing feature'`)
4. Push edin (`git push origin feature/amazing-feature`)
5. Pull Request açın

### Kod Standartları

- Python PEP 8 standartlarına uyun
- Türkçe yorum ve docstring kullanın
- Type hints ekleyin
- Test ekleyin

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Detaylar için [LICENSE](LICENSE) dosyasına bakın.

## 👨‍💻 Geliştirici

**Emre Kaan Durmuş**
- GitHub: [@emrekaandrms](https://github.com/emrekaandrms)
- Email: emrekaandrms@gmail.com

## 🙏 Teşekkürler

- [Ollama](https://ollama.ai/) - AI model sunucusu
- [LLaVA](https://llava-vl.github.io/) - Görüntü analiz modeli
- [Rhino3dm](https://github.com/mcneel/rhino3dm) - 3DM dosya desteği
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern GUI

## 📚 Ek Kaynaklar

- [Detaylı Windows Kılavuzu](README_WINDOWS.md)
- [Ollama Dokümantasyonu](https://github.com/ollama/ollama)
- [Rhino Developer Docs](https://developer.rhino3d.com/)

---

<div align="center">

**⭐ Bu projeyi beğendiyseniz yıldız vermeyi unutmayın! ⭐**

Made with ❤️ in Turkey 🇹🇷

</div>
