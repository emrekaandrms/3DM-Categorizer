#!/usr/bin/env python3
"""
3DM Dosya Kategorileme Sistemi - Test Scripti
Bu script uygulamanın temel fonksiyonlarını test eder.
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

def test_imports():
    """
    Gerekli modüllerin import edilebilirliğini test et
    """
    print("📦 Modül import testleri...")
    
    try:
        import customtkinter
        print("✅ customtkinter")
    except ImportError as e:
        print(f"❌ customtkinter: {e}")
        return False
    
    try:
        import PIL
        print("✅ PIL (Pillow)")
    except ImportError as e:
        print(f"❌ PIL: {e}")
        return False
    
    try:
        import requests
        print("✅ requests")
    except ImportError as e:
        print(f"❌ requests: {e}")
        return False
    
    try:
        import rhino3dm
        print("✅ rhino3dm")
    except ImportError as e:
        print(f"❌ rhino3dm: {e}")
        return False
    
    try:
        import matplotlib
        print("✅ matplotlib")
    except ImportError as e:
        print(f"❌ matplotlib: {e}")
        return False
    
    print("✅ Tüm modüller başarıyla import edildi")
    return True

def test_app_modules():
    """
    Uygulama modüllerini test et
    """
    print("\n🔧 Uygulama modül testleri...")
    
    try:
        from thumbnail_extractor import ThumbnailExtractor
        extractor = ThumbnailExtractor()
        print("✅ ThumbnailExtractor")
    except Exception as e:
        print(f"❌ ThumbnailExtractor: {e}")
        return False
    
    try:
        from llava_analyzer import LlavaAnalyzer
        analyzer = LlavaAnalyzer()
        print("✅ LlavaAnalyzer")
    except Exception as e:
        print(f"❌ LlavaAnalyzer: {e}")
        return False
    
    try:
        from stats_window import StatsWindow, ProgressDialog
        print("✅ StatsWindow, ProgressDialog")
    except Exception as e:
        print(f"❌ StatsWindow: {e}")
        return False
    
    print("✅ Tüm uygulama modülleri başarıyla yüklendi")
    return True

def test_ollama_connection():
    """
    Ollama bağlantısını test et
    """
    print("\n🔗 Ollama bağlantı testi...")
    
    try:
        from llava_analyzer import LlavaAnalyzer
        analyzer = LlavaAnalyzer()
        
        success, message = analyzer.test_connection()
        
        if success:
            print(f"✅ Ollama bağlantısı: {message}")
            return True
        else:
            print(f"⚠️ Ollama bağlantısı: {message}")
            print("   Not: Bu normal olabilir, Ollama çalışmıyor olabilir")
            return False
            
    except Exception as e:
        print(f"❌ Ollama test hatası: {e}")
        return False

def test_gui_creation():
    """
    GUI oluşturma testini yap
    """
    print("\n🖼️ GUI oluşturma testi...")
    
    try:
        # GUI'yi import et ama çalıştırma
        from main import FileCategorizerApp
        print("✅ GUI sınıfı başarıyla import edildi")
        
        # Not: Gerçek GUI testini yapmıyoruz çünkü display gerektirir
        print("   Not: Gerçek GUI testi display gerektirir")
        return True
        
    except Exception as e:
        print(f"❌ GUI oluşturma hatası: {e}")
        return False

def test_file_operations():
    """
    Dosya işlemlerini test et
    """
    print("\n📁 Dosya işlem testleri...")
    
    try:
        # Geçici klasör oluştur
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Test dosyası oluştur
            test_file = temp_path / "test.txt"
            test_file.write_text("Test içeriği")
            
            # Dosya okuma testi
            content = test_file.read_text()
            assert content == "Test içeriği"
            
            # Klasör oluşturma testi
            test_folder = temp_path / "test_folder"
            test_folder.mkdir()
            assert test_folder.exists()
            
            print("✅ Dosya işlemleri başarılı")
            return True
            
    except Exception as e:
        print(f"❌ Dosya işlem hatası: {e}")
        return False

def test_thumbnail_extractor():
    """
    Thumbnail extractor'ı test et
    """
    print("\n🖼️ Thumbnail extractor testi...")
    
    try:
        from thumbnail_extractor import ThumbnailExtractor
        
        extractor = ThumbnailExtractor()
        
        # Test için sahte bir 3dm dosyası oluşturamayız
        # Sadece sınıfın oluşturulabildiğini test ediyoruz
        print("✅ ThumbnailExtractor sınıfı oluşturuldu")
        
        # Cleanup metodunu test et
        extractor.cleanup()
        print("✅ Cleanup metodu çalıştı")
        
        return True
        
    except Exception as e:
        print(f"❌ ThumbnailExtractor test hatası: {e}")
        return False

def run_all_tests():
    """
    Tüm testleri çalıştır
    """
    print("🧪 3DM Dosya Kategorileme Sistemi - Test Paketi")
    print("=" * 60)
    
    tests = [
        ("Modül Import", test_imports),
        ("Uygulama Modülleri", test_app_modules),
        ("Ollama Bağlantısı", test_ollama_connection),
        ("GUI Oluşturma", test_gui_creation),
        ("Dosya İşlemleri", test_file_operations),
        ("Thumbnail Extractor", test_thumbnail_extractor),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name} testi çalışıyor...")
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ Test hatası: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Sonuçları: {passed}/{total} test başarılı")
    
    if passed == total:
        print("🎉 Tüm testler başarılı! Uygulama çalışmaya hazır.")
        return True
    else:
        print("⚠️ Bazı testler başarısız. Sorunları giderin.")
        return False

def main():
    """
    Ana fonksiyon
    """
    success = run_all_tests()
    
    if not success:
        print("\n❌ Test paketi başarısız!")
        sys.exit(1)
    else:
        print("\n✅ Test paketi başarılı!")
        print("Uygulamayı çalıştırmak için: python main.py")

if __name__ == "__main__":
    main()

