#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for thumbnail extraction
"""

import os
import sys
from thumbnail_extractor import ThumbnailExtractor
import logging

# Logging ayarı
logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s [%(levelname)s] %(message)s',
                    datefmt='%H:%M:%S')

def test_single_file():
    """Tek bir 3dm dosyasını test et"""
    # Test dosyası yolu (varsayılan olarak kullanıcının verdiği dosya)
    default_file = r"C:\Render\Source\amerika11_179.3dm"
    test_file = input(f"Test edilecek 3dm dosyasının tam yolunu girin [{default_file}]: ").strip().strip('"')
    
    if not test_file:
        test_file = default_file
    
    if not os.path.exists(test_file):
        print(f"❌ Dosya bulunamadı: {test_file}")
        return
    
    if not test_file.lower().endswith('.3dm'):
        print(f"❌ Bu bir 3dm dosyası değil: {test_file}")
        return
    
    print(f"🔍 Test ediliyor: {test_file}")
    print("-" * 50)
    
    # ThumbnailExtractor oluştur
    extractor = ThumbnailExtractor()
    
    try:
        # Thumbnail çıkar
        thumbnail = extractor.extract_thumbnail_from_3dm(test_file)
        
        if thumbnail:
            print(f"✅ Başarılı! Thumbnail boyutu: {thumbnail.size}")
            
            # Debug için kaydet
            debug_path = extractor.save_thumbnail_for_debug(thumbnail, "test_output")
            if debug_path:
                print(f"💾 Thumbnail kaydedildi: {debug_path}")
                print(f"📂 Explorer ile açmak için: explorer \"{os.path.dirname(debug_path)}\"")
            
            # Base64 dönüştürme testi
            base64_data = extractor.image_to_base64(thumbnail)
            if base64_data:
                print(f"✅ Base64 dönüştürme başarılı: {len(base64_data)} karakter")
                print(f"📊 Base64 önizleme: {base64_data[:100]}...")
            else:
                print("❌ Base64 dönüştürme başarısız")
        else:
            print("❌ Thumbnail çıkarılamadı")
            print("💡 Olası nedenler:")
            print("   • Bu dosyada gömülü thumbnail bulunmuyor")
            print("   • Rhino.Inside ile thumbnail oluşturulamıyor")
            print("   • Dosya bozuk veya erişilemiyor")
            print()
            print("🔧 Çözüm önerileri:")
            print("   • Rhino'da dosyayı açıp 'SaveAs' ile yeniden kaydedin")
            print("   • Rhino'da 'Options > View > Display Options > Screenshot' ayarını kontrol edin")
            print("   • Rhino.Inside doğru kurulu mu kontrol edin")
    
    except Exception as e:
        print(f"❌ Hata: {e}")
        import traceback
        print("🔍 Detaylı hata:")
        traceback.print_exc()
    
    finally:
        # Temizlik
        extractor.cleanup()

def test_folder():
    """Bir klasördeki tüm 3dm dosyalarını test et"""
    folder_path = input("Test edilecek klasörün tam yolunu girin: ").strip().strip('"')
    
    if not os.path.exists(folder_path):
        print(f"❌ Klasör bulunamadı: {folder_path}")
        return
    
    # 3dm dosyalarını bul
    dm_files = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith('.3dm'):
                dm_files.append(os.path.join(root, file))
    
    if not dm_files:
        print(f"❌ Klasörde 3dm dosyası bulunamadı: {folder_path}")
        return
    
    print(f"🔍 {len(dm_files)} adet 3dm dosyası bulundu")
    print("-" * 50)
    
    extractor = ThumbnailExtractor()
    success_count = 0
    
    try:
        for i, file_path in enumerate(dm_files, 1):
            print(f"[{i}/{len(dm_files)}] {os.path.basename(file_path)}")
            
            try:
                thumbnail = extractor.extract_thumbnail_from_3dm(file_path)
                if thumbnail:
                    print(f"  ✅ Başarılı: {thumbnail.size}")
                    success_count += 1
                else:
                    print(f"  ❌ Thumbnail yok")
            except Exception as e:
                print(f"  ❌ Hata: {e}")
    
    finally:
        extractor.cleanup()
    
    print("-" * 50)
    print(f"📊 Sonuç: {success_count}/{len(dm_files)} dosyada thumbnail bulundu")
    if success_count > 0:
        print(f"✅ Sistem çalışıyor! %{(success_count/len(dm_files))*100:.1f} başarı oranı")
    else:
        print("❌ Hiçbir dosyada thumbnail bulunamadı")

def main():
    print("🔧 3DM Thumbnail Extraction Test")
    print("=" * 50)
    print("1. Tek dosya test et")
    print("2. Klasör test et")
    print("q. Çıkış")
    print("-" * 50)
    
    while True:
        choice = input("Seçiminizi yapın (1/2/q): ").strip().lower()
        
        if choice == '1':
            test_single_file()
            break
        elif choice == '2':
            test_folder()
            break
        elif choice == 'q':
            print("👋 Test tamamlandı")
            break
        else:
            print("❌ Geçersiz seçim. Lütfen 1, 2 veya q girin.")

if __name__ == "__main__":
    main() 