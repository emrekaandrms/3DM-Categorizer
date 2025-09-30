#!/usr/bin/env python3
"""
3DM Dosya Kategorileme Sistemi - Exe Builder
Bu script uygulamayı tek bir exe dosyası haline getirir.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def build_exe():
    """
    PyInstaller ile exe dosyası oluştur
    """
    print("3DM Dosya Kategorileme Sistemi - Exe Builder")
    print("=" * 50)
    
    # Mevcut dizin
    current_dir = Path(__file__).parent
    
    # Gerekli dosyaları kontrol et
    required_files = [
        'main.py',
        'thumbnail_extractor.py',
        'llava_analyzer.py',
        'stats_window.py'
    ]
    
    missing_files = []
    for file in required_files:
        if not (current_dir / file).exists():
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Eksik dosyalar: {', '.join(missing_files)}")
        return False
    
    print("✅ Tüm gerekli dosyalar mevcut")
    
    # Build klasörünü temizle
    build_dir = current_dir / "build"
    dist_dir = current_dir / "dist"
    
    if build_dir.exists():
        shutil.rmtree(build_dir)
        print("🧹 Build klasörü temizlendi")
    
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
        print("🧹 Dist klasörü temizlendi")
    
    # PyInstaller komutunu hazırla
    pyinstaller_cmd = [
        "pyinstaller",
        "--onefile",  # Tek dosya
        "--windowed",  # Console penceresi gösterme
        "--name=3DM_Kategorileme_Sistemi",  # Exe adı
        "--icon=NONE",  # İkon yok
        "--add-data=thumbnail_extractor.py:.",  # Ek dosyalar
        "--add-data=llava_analyzer.py:.",
        "--add-data=stats_window.py:.",
        "--hidden-import=customtkinter",  # Gizli importlar
        "--hidden-import=PIL",
        "--hidden-import=PIL._tkinter_finder",
        "--hidden-import=rhino3dm",
        "--hidden-import=matplotlib",
        "--hidden-import=matplotlib.backends.backend_tkagg",
        "--hidden-import=requests",
        "--collect-all=customtkinter",  # Tüm customtkinter dosyalarını dahil et
        "--collect-all=matplotlib",
        "main.py"
    ]
    
    print("🔨 PyInstaller ile exe oluşturuluyor...")
    print(f"Komut: {' '.join(pyinstaller_cmd)}")
    
    try:
        # PyInstaller'ı çalıştır
        result = subprocess.run(
            pyinstaller_cmd,
            cwd=current_dir,
            capture_output=True,
            text=True,
            timeout=300  # 5 dakika timeout
        )
        
        if result.returncode == 0:
            print("✅ Exe dosyası başarıyla oluşturuldu!")
            
            # Exe dosyasının yerini kontrol et
            exe_path = dist_dir / "3DM_Kategorileme_Sistemi.exe"
            if exe_path.exists():
                exe_size = exe_path.stat().st_size / (1024 * 1024)  # MB
                print(f"📁 Exe dosyası: {exe_path}")
                print(f"📏 Boyut: {exe_size:.1f} MB")
                
                # README dosyası oluştur
                create_readme(dist_dir)
                
                return True
            else:
                print("❌ Exe dosyası bulunamadı!")
                return False
        else:
            print("❌ PyInstaller hatası:")
            print(result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ PyInstaller zaman aşımına uğradı!")
        return False
    except Exception as e:
        print(f"❌ Beklenmeyen hata: {str(e)}")
        return False

def create_readme(dist_dir):
    """
    README dosyası oluştur
    """
    readme_content = """# 3DM Dosya Kategorileme Sistemi

## Kurulum ve Kullanım

### Gereksinimler
1. **Ollama**: Bilgisayarınızda Ollama kurulu ve çalışır durumda olmalıdır.
   - İndirme: https://ollama.ai/
   - Kurulum sonrası terminal/cmd'de: `ollama pull llava`

2. **3DM Dosyaları**: Kategorilenmek istenen .3dm dosyaları

### Kullanım Adımları

1. **Ollama'yı Başlatın**
   - Terminal/cmd'de: `ollama serve`
   - Veya Ollama uygulamasını başlatın

2. **Uygulamayı Çalıştırın**
   - `3DM_Kategorileme_Sistemi.exe` dosyasına çift tıklayın

3. **Klasörleri Seçin**
   - Kaynak Klasör: 3dm dosyalarının bulunduğu klasör
   - Hedef Klasör: Kategorilenen dosyaların kopyalanacağı klasör

4. **Ollama Bağlantısını Test Edin**
   - "Test Bağlantı" butonuna tıklayın
   - Bağlantı başarılı olmalıdır

5. **Kategorilemeyi Başlatın**
   - "Kategorilemeyi Başlat" butonuna tıklayın
   - İşlem tamamlandıktan sonra "İstatistikler" butonunu kullanabilirsiniz

### Kategoriler
- **Mobilya**: Masa, sandalye, dolap, koltuk vb.
- **Araç**: Araba, kamyon, motorsiklet, uçak vb.
- **Makine**: Motor, pompa, dişli, alet vb.
- **Elektronik**: Telefon, bilgisayar, televizyon vb.
- **Yapı**: Bina, ev, köprü, kapı vb.
- **Dekoratif**: Vazo, heykel, süs eşyası vb.
- **Diğer**: Yukarıdakilerden hiçbirine uymayan

### Sorun Giderme

**"Ollama bağlantısı başarısız" hatası:**
- Ollama'nın çalıştığından emin olun
- URL'nin doğru olduğunu kontrol edin (varsayılan: http://localhost:11434)

**"Model bulunamadı" hatası:**
- Terminal/cmd'de: `ollama pull llava`

**"Thumbnail çıkarılamadı" hatası:**
- 3dm dosyasının bozuk olmadığından emin olun
- Dosyanın Rhino ile açılabildiğini kontrol edin

### Teknik Destek
Bu uygulama açık kaynak kodlu olarak geliştirilmiştir.
Sorunlar için lütfen geliştirici ile iletişime geçin.

---
Geliştirici: Manus AI Assistant
Versiyon: 1.0
Tarih: 2025
"""
    
    readme_path = dist_dir / "README.txt"
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"📄 README dosyası oluşturuldu: {readme_path}")

def main():
    """
    Ana fonksiyon
    """
    success = build_exe()
    
    if success:
        print("\n🎉 Build işlemi tamamlandı!")
        print("📁 dist/ klasöründe exe dosyasını bulabilirsiniz.")
    else:
        print("\n❌ Build işlemi başarısız!")
        sys.exit(1)

if __name__ == "__main__":
    main()

