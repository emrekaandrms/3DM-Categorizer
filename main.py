import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import threading
import json
import base64
import requests
from PIL import Image, ImageTk
import rhino3dm
from pathlib import Path
import shutil
import time
import csv
from datetime import datetime
from thumbnail_extractor import ThumbnailExtractor
from llava_analyzer import LlavaAnalyzer
from stats_window import StatsWindow, ProgressDialog

# CustomTkinter tema ayarları
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class FileCategorizerApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("3DM Mücevher Etiketleme Sistemi")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Değişkenler
        self.source_folder = tk.StringVar()
        self.ollama_url = tk.StringVar(value="http://localhost:11434")
        self.model_name = tk.StringVar(value="llava:34b-v1.6-q8_0")
        self.is_processing = False
        self.total_files = 0
        self.processed_files = 0
        self.category_stats = {}
        
        # Modüller
        self.thumbnail_extractor = ThumbnailExtractor()
        self.llava_analyzer = LlavaAnalyzer()
        
        self.setup_ui()
        
    def setup_ui(self):
        # Ana başlık
        title_label = ctk.CTkLabel(
            self.root, 
            text="💎 3DM Mücevher Etiketleme Sistemi", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)
        
        # Ana frame
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Kaynak klasör seçimi
        source_frame = ctk.CTkFrame(main_frame)
        source_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(source_frame, text="Kaynak Klasör:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=10, pady=5)
        
        source_input_frame = ctk.CTkFrame(source_frame)
        source_input_frame.pack(fill="x", padx=10, pady=5)
        
        self.source_entry = ctk.CTkEntry(source_input_frame, textvariable=self.source_folder, placeholder_text="3DM dosyalarının bulunduğu klasörü seçin...")
        self.source_entry.pack(side="left", fill="x", expand=True, padx=5)
        
        ctk.CTkButton(source_input_frame, text="Gözat", command=self.select_source_folder, width=80).pack(side="right", padx=5)
        
        # Bilgi etiketi
        info_frame = ctk.CTkFrame(main_frame)
        info_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(info_frame, text="ℹ️ Bilgi:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=10, pady=5)
        ctk.CTkLabel(info_frame, text="Dosyalar yerinde etiketlenir. Kopyalama yapılmaz, dosya adları değiştirilir.", 
                    font=ctk.CTkFont(size=12)).pack(anchor="w", padx=10, pady=2)
        
        # Ollama ayarları
        ollama_frame = ctk.CTkFrame(main_frame)
        ollama_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(ollama_frame, text="Ollama Ayarları:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=10, pady=5)
        
        ollama_settings_frame = ctk.CTkFrame(ollama_frame)
        ollama_settings_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(ollama_settings_frame, text="URL:").pack(side="left", padx=5)
        ctk.CTkEntry(ollama_settings_frame, textvariable=self.ollama_url, width=200).pack(side="left", padx=5)
        
        ctk.CTkLabel(ollama_settings_frame, text="Model:").pack(side="left", padx=5)
        ctk.CTkEntry(ollama_settings_frame, textvariable=self.model_name, width=100).pack(side="left", padx=5)
        
        ctk.CTkButton(ollama_settings_frame, text="Test Bağlantı", command=self.test_ollama_connection, width=120).pack(side="right", padx=5)
        
        # İlerleme durumu
        progress_frame = ctk.CTkFrame(main_frame)
        progress_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(progress_frame, text="İlerleme Durumu:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=10, pady=5)
        
        self.progress_bar = ctk.CTkProgressBar(progress_frame)
        self.progress_bar.pack(fill="x", padx=10, pady=5)
        self.progress_bar.set(0)
        
        self.progress_label = ctk.CTkLabel(progress_frame, text="Hazır")
        self.progress_label.pack(padx=10, pady=5)
        
        # Log alanı
        log_frame = ctk.CTkFrame(main_frame)
        log_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(log_frame, text="İşlem Günlüğü:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=10, pady=5)
        
        self.log_text = ctk.CTkTextbox(log_frame, height=150)
        self.log_text.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Dry-Run seçeneği
        dry_run_frame = ctk.CTkFrame(main_frame)
        dry_run_frame.pack(fill="x", padx=20, pady=5)
        self.dry_run_var = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(dry_run_frame, text="Dry-Run (dosya adını değiştirme)", variable=self.dry_run_var).pack(anchor="w", padx=10, pady=5)

        # Kontrol butonları
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", padx=20, pady=10)
        
        self.start_button = ctk.CTkButton(button_frame, text="🏷️ Etiketlemeyi Başlat", command=self.start_categorization, 
                                         font=ctk.CTkFont(size=16, weight="bold"), height=40)
        self.start_button.pack(side="left", padx=10, pady=10)
        
        self.stop_button = ctk.CTkButton(button_frame, text="Durdur", command=self.stop_categorization, 
                                        font=ctk.CTkFont(size=16, weight="bold"), height=40, state="disabled")
        self.stop_button.pack(side="left", padx=10, pady=10)
        
        self.stats_button = ctk.CTkButton(button_frame, text="İstatistikler", command=self.show_stats, 
                                         height=40, state="disabled")
        self.stats_button.pack(side="left", padx=10, pady=10)
        
        ctk.CTkButton(button_frame, text="Günlüğü Temizle", command=self.clear_log, height=40).pack(side="right", padx=10, pady=10)
    
    def select_source_folder(self):
        folder = filedialog.askdirectory(title="Kaynak klasörü seçin")
        if folder:
            self.source_folder.set(folder)
            self.log_message(f"Kaynak klasör seçildi: {folder}")
            self.log_message("ℹ️ Dosyalar yerinde etiketlenecek, kopyalanmayacak")
    
    def test_ollama_connection(self):
        # Analyzer'ı güncel ayarlarla güncelle
        self.llava_analyzer.ollama_url = self.ollama_url.get()
        self.llava_analyzer.model_name = self.model_name.get()
        
        success, message = self.llava_analyzer.test_connection()
        
        if success:
            self.log_message(f"✓ {message}")
            messagebox.showinfo("Başarılı", message)
        else:
            self.log_message(f"✗ {message}")
            messagebox.showerror("Hata", message)
    
    def log_message(self, message):
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")
        self.root.update_idletasks()
    
    def show_stats(self):
        if self.category_stats:
            # Hem kategori hem tag istatistiklerini gönder
            tag_stats = getattr(self, 'tag_stats', {})
            StatsWindow(self.root, self.category_stats, tag_stats)
        else:
            messagebox.showinfo("Bilgi", "Henüz kategorileme işlemi yapılmadı!")
    
    def clear_log(self):
        self.log_text.delete("1.0", "end")
    
    def start_categorization(self):
        if not self.source_folder.get():
            messagebox.showerror("Hata", "Lütfen kaynak klasörü seçin!")
            return
        
        if not os.path.exists(self.source_folder.get()):
            messagebox.showerror("Hata", "Kaynak klasör bulunamadı!")
            return
        
        self.dry_run = bool(self.dry_run_var.get())
        self.is_processing = True
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        
        # İşlemi ana thread'de başlat (Rhino.Inside için gerekli)
        self.root.after(100, self.categorize_files)
    
    def stop_categorization(self):
        self.is_processing = False
        # Dosya kuyruğunu temizle
        if hasattr(self, 'file_queue'):
            self.file_queue.clear()
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        self.log_message("İşlem durduruldu")
    
    def categorize_files(self):
        try:
            # İstatistikleri sıfırla
            self.category_stats = {}
            self.tag_stats = {}
            # Bu oturumda kullanılacak yeni dosya adlarını takip et (benzersizlik)
            self.used_names = set()
            
            # 3dm dosyalarını bul
            source_path = Path(self.source_folder.get())
            dm_files = list(source_path.rglob("*.3dm"))
            
            self.total_files = len(dm_files)
            self.processed_files = 0
            
            if self.total_files == 0:
                self.log_message("Kaynak klasörde 3dm dosyası bulunamadı!")
                self.is_processing = False
                self.start_button.configure(state="normal")
                self.stop_button.configure(state="disabled")
                return
            
            self.log_message(f"Toplam {self.total_files} adet 3dm dosyası bulundu")
            
            # CSV log dosyasını oluştur
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.csv_path = Path(self.source_folder.get()) / f"etiket_log_{timestamp_str}.csv"
            try:
                self.csv_file = open(self.csv_path, 'w', newline='', encoding='utf-8')
                self.csv_writer = csv.writer(self.csv_file)
                self.csv_writer.writerow(["original_path", "new_path", "original_name", "new_name", "category", "tags_en", "tags_tr", "confidence", "flag", "timestamp"])
            except Exception as ce:
                self.log_message(f"CSV oluşturma hatası: {ce}")
                self.csv_file = None
                self.csv_writer = None
            
            # Dosya listesini sınıf değişkenine kaydet
            self.file_queue = dm_files
            
            # İlk dosyayı işle
            self.process_next_file()
            
        except Exception as e:
            self.log_message(f"✗ Genel hata: {str(e)}")
            messagebox.showerror("Hata", f"Genel hata: {str(e)}")
            self.is_processing = False
            self.start_button.configure(state="normal")
            self.stop_button.configure(state="disabled")
    
    def process_next_file(self):
        """Sıradaki dosyayı işle (ana thread'de)"""
        if not self.is_processing or not hasattr(self, 'file_queue') or not self.file_queue:
            # İşlem tamamlandı
            if self.is_processing:
                self.log_message("✓ Kategorileme işlemi tamamlandı!")
                self.stats_button.configure(state="normal")
                messagebox.showinfo("Tamamlandı", "Kategorileme işlemi başarıyla tamamlandı!")
            
            # CSV dosyasını kapat
            if hasattr(self, 'csv_file') and self.csv_file:
                try:
                    if getattr(self, 'csv_file', None):
                        try:
                            self.csv_file.flush()
                            os.fsync(self.csv_file.fileno())
                        except Exception:
                            pass
                    self.csv_file.close()
                    self.log_message(f"CSV log kaydedildi: {self.csv_path}")
                except:
                    pass
            self.is_processing = False
            self.start_button.configure(state="normal")
            self.stop_button.configure(state="disabled")
            return
        
        # Sıradaki dosyayı al
        file_path = self.file_queue.pop(0)
        
        try:
            self.log_message(f"İşleniyor: {file_path.name}")
            
            # 1) Thumbnail çıkar (Rhino.Inside ana thread gerektirir)
            thumbnail = self.extract_thumbnail(file_path)
            if thumbnail is None:
                self.log_message(f"⚠ Thumbnail çıkarılamadı: {file_path.name}")
                # İstatistiğe ekle
                self.category_stats['hata'] = self.category_stats.get('hata', 0) + 1
                # CSV'ye yine de satır yaz
                if getattr(self, 'csv_writer', None):
                    try:
                        self.csv_writer.writerow([
                            str(file_path),
                            "",
                            file_path.name,
                            "",
                            "hata",
                            "",
                            "",
                            "0",
                            "thumbnail_error",
                            datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        ])
                        try:
                            self.csv_file.flush(); os.fsync(self.csv_file.fileno())
                        except Exception:
                            pass
                    except Exception as ce:
                        self.log_message(f"CSV yazım hatası: {ce}")
                # Sonraki dosyaya geç
                self.root.after(10, self.process_next_file)
                return
            
            # 2) Ağ çağrılarını arka planda yap (UI donmasın)
            def _bg():
                try:
                    analysis_result = self.analyze_with_llava(thumbnail)
                except Exception as ex:
                    analysis_result = None
                # Sonucu ana thread'e aktar
                self.root.after(0, lambda: self._apply_analysis_result(file_path, analysis_result))
            
            threading.Thread(target=_bg, daemon=True).start()
            # Bu fonksiyon burada biter; sonuç gelince _apply_analysis_result devam eder
            return
            
        except Exception as e:
            self.log_message(f"✗ Hata ({file_path.name}): {str(e)}")
            # İstatistiğe ekle
            self.category_stats['hata'] = self.category_stats.get('hata', 0) + 1
            # Sıradaki dosya
            self.root.after(10, self.process_next_file)

    def _apply_analysis_result(self, file_path, analysis_result):
        """Arka plan analiz sonucunu ana thread'de uygula ve sıradaki dosyaya geç."""
        if not self.is_processing:
            return
        try:
            # Varsayılanlar
            category = 'Kolye Ucu'
            tags = []
            confidence = 0
            flag = 'low_conf'
            tags_en = []
            tags_tr = []
            
            if analysis_result is None:
                self.log_message(f"⚠ Analiz başarısız: {file_path.name}")
            else:
                category = analysis_result.get('category', category)
                tags = analysis_result.get('tags_tr', analysis_result.get('tags_en', [])) or []
                confidence = analysis_result.get('confidence', 0)
                flag = analysis_result.get('flag', 'ok')
                tags_en = analysis_result.get('tags_en', [])
                tags_tr = analysis_result.get('tags_tr', [])
            
            # Log
            tag_str = ', '.join(tags) if tags else 'etiket yok'
            self.log_message(f"✓ Analiz: {category} - [{tag_str}] ({confidence}%, {flag})")
            
            # İstatistik
            self.category_stats[category] = self.category_stats.get(category, 0) + 1
            if not hasattr(self, 'tag_stats'):
                self.tag_stats = {}
            for t in tags:
                self.tag_stats[t] = self.tag_stats.get(t, 0) + 1
            
            # Dosyayı etiketle (yalnızca uygun ise)
            new_path = None
            # Önerilen benzersiz yeni adı önceden hesapla (CSV için de yazacağız)
            proposed_new_name = self._compute_unique_new_name(file_path, category, tags)
            if (not getattr(self, 'dry_run', True)) and flag != 'low_conf':
                new_path = self.tag_file(file_path, category, tags)
                # Gerçekleşen adı rezerve et
                if new_path is not None:
                    self.used_names.add(new_path.name)
            else:
                # Dry-run veya low_conf durumunda sadece ismi rezerve et (öneri)
                if proposed_new_name:
                    self.used_names.add(proposed_new_name)
            
            # CSV'ye HER ZAMAN yaz (dry-run ve low_conf dahil)
            if getattr(self, 'csv_writer', None):
                try:
                    self.csv_writer.writerow([
                        str(file_path),
                        str(new_path) if new_path else "",
                        file_path.name,
                        new_path.name if new_path else (proposed_new_name or ""),
                        category,
                        '|'.join(tags_en),
                        '|'.join(tags_tr),
                        str(confidence),
                        flag,
                        datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    ])
                    # anında diske bas
                    try:
                        self.csv_file.flush(); os.fsync(self.csv_file.fileno())
                    except Exception:
                        pass
                except Exception as ce:
                    self.log_message(f"CSV yazım hatası: {ce}")
            
            # İlerleme güncelle
            self.processed_files += 1
            progress = self.processed_files / max(1, self.total_files)
            self.progress_bar.set(progress)
            self.progress_label.configure(text=f"{self.processed_files}/{self.total_files} dosya işlendi")
        except Exception as e:
            self.log_message(f"✗ Sonuç uygulama hatası ({file_path.name}): {str(e)}")
        
        # Sonraki dosya
        self.root.after(10, self.process_next_file)
    
    def extract_thumbnail(self, file_path):
        return self.thumbnail_extractor.extract_thumbnail_from_3dm(file_path)
    
    def analyze_with_llava(self, image):
        try:
            # Görüntüyü base64'e dönüştür
            image_base64 = self.thumbnail_extractor.image_to_base64(image)
            if not image_base64:
                return None
            
            # Analyzer'ı güncel ayarlarla güncelle
            self.llava_analyzer.ollama_url = self.ollama_url.get()
            self.llava_analyzer.model_name = self.model_name.get()
            
            # Mücevher analizi yap (kategori + taglar)
            result = self.llava_analyzer.analyze_jewelry(image_base64)
            return result
            
        except Exception as e:
            self.log_message(f"LLaVA analiz hatası: {str(e)}")
            return None
    
    def image_to_base64(self, image):
        # Bu fonksiyon artık thumbnail_extractor'da
        return self.thumbnail_extractor.image_to_base64(image)
    
    def tag_file(self, file_path, category, tags):
        """
        Dosya adına kategori ve etiketleri ekle
        Format: originalname_kategori_etiket1_etiket2.3dm
        """
        try:
            # Orijinal dosya bilgilerini al
            original_dir = file_path.parent
            original_name = file_path.stem  # .3dm uzantısı olmadan
            extension = file_path.suffix  # .3dm
            
            # Etiketleri temizle ve hazırla
            clean_tags = []
            if tags:
                for tag in tags[:3]:  # Maksimum 3 etiket
                    clean_tag = self.sanitize_tag_name(tag)
                    if clean_tag and clean_tag not in clean_tags:
                        clean_tags.append(clean_tag)
            
            # Kategoriyi temizle
            clean_category = self.sanitize_tag_name(category)
            
            # Yeni dosya adını oluştur
            if clean_tags:
                tag_string = '_'.join(clean_tags)
                base_name = f"{original_name}_{clean_category}_{tag_string}"
            else:
                base_name = f"{original_name}_{clean_category}_sade"
            
            # Benzersiz isim üret (oturum ve disk bazlı)
            counter = 0
            while True:
                suffix = f"_{counter}" if counter > 0 else ""
                candidate = f"{base_name}{suffix}{extension}"
                new_path = original_dir / candidate
                if (not new_path.exists()) and (candidate not in getattr(self, 'used_names', set())):
                    new_name = candidate
                    break
                counter += 1
            
            # Dosyayı yeniden adlandır
            if new_path != file_path:  # Eğer isim değişecekse
                file_path.rename(new_path)
                self.log_message(f"✓ Etiketlendi: {original_name}{extension} → {new_name}")
                return new_path
            else:
                self.log_message(f"≈ Zaten etiketli: {file_path.name}")
                return file_path
            
        except Exception as e:
            self.log_message(f"Etiketleme hatası ({file_path.name}): {str(e)}")
            return None

    def _compute_unique_new_name(self, file_path, category, tags):
        """Yeniden adlandırmadan benzersiz yeni adı hesapla (CSV için)."""
        try:
            original_dir = file_path.parent
            original_name = file_path.stem
            extension = file_path.suffix
            clean_category = self.sanitize_tag_name(category)
            clean_tags = []
            if tags:
                for tag in tags[:3]:
                    ct = self.sanitize_tag_name(tag)
                    if ct and ct not in clean_tags:
                        clean_tags.append(ct)
            if clean_tags:
                tag_string = '_'.join(clean_tags)
                base_name = f"{original_name}_{clean_category}_{tag_string}"
            else:
                base_name = f"{original_name}_{clean_category}_sade"
            counter = 0
            while True:
                suffix = f"_{counter}" if counter > 0 else ""
                candidate = f"{base_name}{suffix}{extension}"
                cand_path = original_dir / candidate
                if (not cand_path.exists()) and (candidate not in getattr(self, 'used_names', set())):
                    return candidate
                counter += 1
        except Exception:
            return ""
    
    def sanitize_tag_name(self, name):
        """
        Windows dosya sistemi için etiket adını temizle
        """
        if not name:
            return ""
        
        # String'e çevir
        name = str(name).strip()
        
        # Yasak karakterleri temizle
        forbidden_chars = '<>:"/\\|?*. '
        for char in forbidden_chars:
            name = name.replace(char, '')
        
        # Türkçe karakterleri değiştir
        turkish_chars = {
            'ç': 'c', 'ğ': 'g', 'ı': 'i', 'ö': 'o', 'ş': 's', 'ü': 'u',
            'Ç': 'C', 'Ğ': 'G', 'İ': 'I', 'Ö': 'O', 'Ş': 'S', 'Ü': 'U'
        }
        for turkish, english in turkish_chars.items():
            name = name.replace(turkish, english)
        
        # Çok uzun isimleri kısalt
        if len(name) > 20:
            name = name[:20]
        
        # Boş isim kontrolü
        if not name:
            return "etiket"
            
        return name.lower()
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = FileCategorizerApp()
    app.run()

