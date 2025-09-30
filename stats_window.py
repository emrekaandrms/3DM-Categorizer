import customtkinter as ctk
import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.patches as patches

class StatsWindow:
    def __init__(self, parent, category_stats, tag_stats=None):
        self.parent = parent
        self.category_stats = category_stats
        self.tag_stats = tag_stats or {}
        
        # Yeni pencere oluştur
        self.window = ctk.CTkToplevel(parent)
        self.window.title("Mücevher Kategorileme İstatistikleri")
        self.window.geometry("800x700")
        self.window.resizable(True, True)
        
        # Pencereyi ana pencerenin üstünde tut
        self.window.transient(parent)
        self.window.grab_set()
        
        self.setup_ui()
    
    def setup_ui(self):
        # Ana frame
        main_frame = ctk.CTkFrame(self.window)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Başlık
        title_label = ctk.CTkLabel(
            main_frame, 
            text="🔍 Mücevher Kategorileme İstatistikleri", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Tab view oluştur
        self.tabview = ctk.CTkTabview(main_frame, width=750, height=550)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Ana Kategoriler sekmesi
        self.tabview.add("📂 Ana Kategoriler")
        self.create_category_tab()
        
        # Etiketler sekmesi
        if self.tag_stats:
            self.tabview.add("🏷️ Etiketler")
            self.create_tags_tab()
        
        # Özet sekmesi
        self.tabview.add("📊 Özet")
        self.create_summary_tab()
        
        # Kapat butonu
        close_button = ctk.CTkButton(
            main_frame, 
            text="Kapat", 
            command=self.window.destroy,
            width=120,
            height=32
        )
        close_button.pack(pady=15)
    
    def create_category_tab(self):
        """Ana kategoriler sekmesi"""
        tab_frame = self.tabview.tab("📂 Ana Kategoriler")
        
        # İstatistik tablosu
        self.create_stats_table(tab_frame, self.category_stats, "Ana Kategori Dağılımı")
        
        # Grafik
        self.create_chart(tab_frame, self.category_stats, "Ana Kategori Dağılımı")
    
    def create_tags_tab(self):
        """Etiketler sekmesi"""
        tab_frame = self.tabview.tab("🏷️ Etiketler")
        
        # En popüler etiketleri al (top 15)
        top_tags = dict(sorted(self.tag_stats.items(), key=lambda x: x[1], reverse=True)[:15])
        
        # İstatistik tablosu
        self.create_stats_table(tab_frame, top_tags, "En Popüler Etiketler (Top 15)")
        
        # Grafik
        self.create_chart(tab_frame, top_tags, "En Popüler Etiketler", chart_type="horizontal")
    
    def create_summary_tab(self):
        """Özet sekmesi"""
        tab_frame = self.tabview.tab("📊 Özet")
        
        # Özet bilgileri frame
        summary_frame = ctk.CTkFrame(tab_frame)
        summary_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            summary_frame, 
            text="📈 İşlem Özeti", 
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=10)
        
        # Genel istatistikler
        total_files = sum(self.category_stats.values())
        total_categories = len([k for k, v in self.category_stats.items() if v > 0])
        total_tags = len(self.tag_stats)
        total_tag_usage = sum(self.tag_stats.values())
        
        stats_info = [
            f"📁 Toplam İşlenen Dosya: {total_files}",
            f"📂 Kullanılan Ana Kategori: {total_categories}",
            f"🏷️ Toplam Farklı Etiket: {total_tags}",
            f"🔖 Toplam Etiket Kullanımı: {total_tag_usage}",
            f"📊 Dosya Başına Ortalama Etiket: {total_tag_usage/total_files:.1f}" if total_files > 0 else "📊 Dosya Başına Ortalama Etiket: 0"
        ]
        
        for info in stats_info:
            info_label = ctk.CTkLabel(
                summary_frame, 
                text=info, 
                font=ctk.CTkFont(size=14)
            )
            info_label.pack(pady=5, anchor="w", padx=20)
        
        # En popüler kategori ve etiket
        if self.category_stats:
            top_category = max(self.category_stats.items(), key=lambda x: x[1])
            top_cat_label = ctk.CTkLabel(
                summary_frame, 
                text=f"🥇 En Popüler Kategori: {top_category[0]} ({top_category[1]} dosya)",
                font=ctk.CTkFont(size=14, weight="bold")
            )
            top_cat_label.pack(pady=5, anchor="w", padx=20)
        
        if self.tag_stats:
            top_tag = max(self.tag_stats.items(), key=lambda x: x[1])
            top_tag_label = ctk.CTkLabel(
                summary_frame, 
                text=f"🏆 En Popüler Etiket: {top_tag[0]} ({top_tag[1]} kullanım)",
                font=ctk.CTkFont(size=14, weight="bold")
            )
            top_tag_label.pack(pady=5, anchor="w", padx=20)
    
    def create_stats_table(self, parent, stats_data, title):
        # Tablo frame
        table_frame = ctk.CTkFrame(parent)
        table_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            table_frame, 
            text=title, 
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        # Tablo için scrollable frame
        scrollable_frame = ctk.CTkScrollableFrame(table_frame, height=180)
        scrollable_frame.pack(fill="x", padx=10, pady=5)
        
        # Başlık satırı
        header_frame = ctk.CTkFrame(scrollable_frame)
        header_frame.pack(fill="x", pady=2)
        
        ctk.CTkLabel(header_frame, text="İsim", width=200, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
        ctk.CTkLabel(header_frame, text="Sayı", width=80, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
        ctk.CTkLabel(header_frame, text="Yüzde", width=80, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
        
        # Veri satırları
        total_items = sum(stats_data.values())
        
        for item, count in sorted(stats_data.items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                percentage = (count / total_items) * 100 if total_items > 0 else 0
                
                row_frame = ctk.CTkFrame(scrollable_frame)
                row_frame.pack(fill="x", pady=1)
                
                # İsmi güzelleştir
                display_name = item.replace('_', ' ').title() if isinstance(item, str) else str(item)
                
                ctk.CTkLabel(row_frame, text=display_name, width=200).pack(side="left", padx=5)
                ctk.CTkLabel(row_frame, text=str(count), width=80).pack(side="left", padx=5)
                ctk.CTkLabel(row_frame, text=f"{percentage:.1f}%", width=80).pack(side="left", padx=5)
        
        # Toplam
        if total_items > 0:
            total_frame = ctk.CTkFrame(scrollable_frame)
            total_frame.pack(fill="x", pady=2)
            
            ctk.CTkLabel(total_frame, text="TOPLAM", width=200, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
            ctk.CTkLabel(total_frame, text=str(total_items), width=80, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
            ctk.CTkLabel(total_frame, text="100.0%", width=80, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
    
    def create_chart(self, parent, stats_data, title, chart_type="vertical"):
        # Grafik frame
        chart_frame = ctk.CTkFrame(parent)
        chart_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            chart_frame, 
            text="📊 " + title, 
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        # Matplotlib figürü oluştur
        if chart_type == "horizontal":
            fig, ax = plt.subplots(figsize=(10, 6))
        else:
            fig, ax = plt.subplots(figsize=(10, 4))
            
        fig.patch.set_facecolor('#212121')  # Dark theme için
        ax.set_facecolor('#212121')
        
        # Veriyi hazırla
        items = []
        counts = []
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', 
                 '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf',
                 '#aec7e8', '#ffbb78', '#98df8a', '#ff9896', '#c5b0d5']
        
        for i, (item, count) in enumerate(sorted(stats_data.items(), key=lambda x: x[1], reverse=True)):
            if count > 0:
                display_name = item.replace('_', ' ').title() if isinstance(item, str) else str(item)
                items.append(display_name)
                counts.append(count)
        
        if not items:
            # Veri yoksa boş grafik göster
            ax.text(0.5, 0.5, 'Veri Yok', ha='center', va='center', 
                   transform=ax.transAxes, color='white', fontsize=16)
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
        else:
            # Grafik oluştur
            if chart_type == "horizontal":
                bars = ax.barh(items, counts, color=colors[:len(items)])
                ax.set_xlabel('Kullanım Sayısı', color='white')
                ax.set_ylabel('Etiketler', color='white')
                
                # Bar yanında değerleri göster
                for bar, count in zip(bars, counts):
                    width = bar.get_width()
                    ax.text(width + max(counts)*0.01, bar.get_y() + bar.get_height()/2,
                           str(count), ha='left', va='center', color='white')
            else:
                bars = ax.bar(items, counts, color=colors[:len(items)])
                ax.set_xlabel('Kategoriler', color='white')
                ax.set_ylabel('Dosya Sayısı', color='white')
                
                # Bar üzerinde değerleri göster
                for bar, count in zip(bars, counts):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + max(counts)*0.01,
                           str(count), ha='center', va='bottom', color='white')
                
                # X ekseni etiketlerini döndür
                plt.xticks(rotation=45, ha='right')
        
        ax.set_title(title, color='white', fontsize=14, fontweight='bold')
        ax.tick_params(colors='white')
        plt.tight_layout()
        
        # Canvas oluştur ve frame'e ekle
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)

class ProgressDialog:
    def __init__(self, parent, title="İşlem Devam Ediyor"):
        self.parent = parent
        
        # Dialog penceresi oluştur
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x200")
        self.dialog.resizable(False, False)
        
        # Pencereyi merkeze al
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Pencereyi kapatmayı engelle
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.setup_ui()
    
    def setup_ui(self):
        # Ana frame
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Durum etiketi
        self.status_label = ctk.CTkLabel(
            main_frame, 
            text="İşlem başlatılıyor...", 
            font=ctk.CTkFont(size=14)
        )
        self.status_label.pack(pady=10)
        
        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(main_frame)
        self.progress_bar.pack(fill="x", padx=20, pady=10)
        self.progress_bar.set(0)
        
        # Detay etiketi
        self.detail_label = ctk.CTkLabel(
            main_frame, 
            text="", 
            font=ctk.CTkFont(size=12)
        )
        self.detail_label.pack(pady=5)
        
        # İptal butonu
        self.cancel_button = ctk.CTkButton(
            main_frame, 
            text="İptal", 
            command=self.cancel_operation,
            width=100
        )
        self.cancel_button.pack(pady=10)
        
        self.cancelled = False
    
    def update_progress(self, current, total, status="", detail=""):
        if total > 0:
            progress = current / total
            self.progress_bar.set(progress)
        
        if status:
            self.status_label.configure(text=status)
        
        if detail:
            self.detail_label.configure(text=detail)
        
        # Pencereyi güncelle
        self.dialog.update_idletasks()
    
    def cancel_operation(self):
        self.cancelled = True
        self.cancel_button.configure(text="İptal Ediliyor...", state="disabled")
    
    def is_cancelled(self):
        return self.cancelled
    
    def close(self):
        self.dialog.destroy()
    
    def on_closing(self):
        # Kullanıcı X butonuna basarsa iptal et
        self.cancel_operation()

# Test fonksiyonu
def test_stats_window():
    """
    İstatistik penceresini test et
    """
    import tkinter as tk
    
    root = tk.Tk()
    root.withdraw()  # Ana pencereyi gizle
    
    # Test verisi
    test_category_stats = {
        'mobilya': 45,
        'araç': 23,
        'makine': 67,
        'elektronik': 12,
        'yapı': 8,
        'dekoratif': 15,
        'diğer': 30
    }
    
    test_tag_stats = {
        'etiket1': 100,
        'etiket2': 80,
        'etiket3': 70,
        'etiket4': 60,
        'etiket5': 50,
        'etiket6': 40,
        'etiket7': 30,
        'etiket8': 20,
        'etiket9': 10,
        'etiket10': 5,
        'etiket11': 3,
        'etiket12': 2,
        'etiket13': 1
    }
    
    stats_window = StatsWindow(root, test_category_stats, test_tag_stats)
    root.mainloop()

if __name__ == "__main__":
    test_stats_window()

