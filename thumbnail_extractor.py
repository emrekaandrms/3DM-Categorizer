import rhino3dm
import io
import base64
from PIL import Image
import tempfile
import os
import time
import logging

# --------------------------------------------------
# Basit logger ayarı
# --------------------------------------------------
logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s [%(levelname)s] %(message)s',
                    datefmt='%H:%M:%S')
logger = logging.getLogger("ThumbnailExtractor")

class ThumbnailExtractor:
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
    
    def extract_thumbnail_from_3dm(self, file_path):
        logger.debug(f"\n--- ({file_path}) için thumbnail çıkarma denemesi başladı ---")
        """
        3dm dosyasından thumbnail çıkarır
        Returns: PIL Image objesi veya None
        """
        try:
            # 3dm dosyasını oku
            file3dm = rhino3dm.File3dm.Read(str(file_path))
            if file3dm is None:
                logger.debug(f"3dm dosyası okunamadı: {file_path}")
                return None
            
            # Preview image'ı al
            settings = file3dm.Settings
            if settings is None:
                logger.debug("Settings None döndü")
                return None
            
            # Render settings kontrol et
            render_settings = settings.RenderSettings
            if render_settings is None:
                logger.debug("RenderSettings None -> Açıklama okunamadı")
                return None
            
            # Preview image'ı al (Rhino 7 ve Rhino 8 uyumlu)
            preview_image = None
            # Rhino 7 / eski openNURBS – PreviewImage alanı
            if hasattr(render_settings, "PreviewImage"):
                logger.debug("RenderSettings.PreviewImage mevcut → Rhino7 yolu")
                preview_image = render_settings.PreviewImage
            # Rhino 8 – Thumbnail alanı doğrudan File3dm içinde
            elif hasattr(file3dm, "Thumbnail"):
                logger.debug("File3dm.Thumbnail mevcut → Rhino8 yolu")
                preview_image = file3dm.Thumbnail
            # Rhino 8 beta – GetPreviewImage() metodu
            elif hasattr(render_settings, "GetPreviewImage"):
                logger.debug("RenderSettings.GetPreviewImage() dene → Rhino8 beta yolu")
                try:
                    preview_image = render_settings.GetPreviewImage()
                except Exception as ge:
                    logger.debug(f"GetPreviewImage hata: {ge}")

            if preview_image is None:
                logger.debug("Gömülü thumbnail bulunamadı, Rhino.Inside fallback deneniyor")
                # Fallback 1: Try Rhino.Inside to read preview (works even if not saved inside file)
                preview_image = self._preview_via_rhinoinside(file_path)

            if preview_image is None and os.name == 'nt':
                logger.debug("Windows Shell fallback da geçici olarak devre dışı")
                # Fallback 2: Windows shell thumbnail (geçici olarak devre dışı)
                # preview_image = self._preview_via_windows_shell(file_path)

            if preview_image is None:
                logger.warning(f"Preview image bulunamadı: {file_path}")
                return None
            
            # Preview image kontrolü - PIL Image mi yoksa rhino3dm image mi?
            if hasattr(preview_image, 'size'):
                # Bu zaten bir PIL Image (Rhino.Inside'dan geldi)
                logger.debug(f"PIL Image algılandı: {preview_image.size}")
                image = preview_image
                
                # RGB'ye dönüştür (eğer RGBA ise şeffaflığı kaldır)
                if image.mode == 'RGBA':
                    background = Image.new('RGB', image.size, (255, 255, 255))
                    background.paste(image, mask=image.split()[-1])
                    image = background
                elif image.mode != 'RGB':
                    image = image.convert('RGB')
                
                return image
            
            # rhino3dm preview image formatı (eski kod)
            width = preview_image.Width
            height = preview_image.Height
            
            if width == 0 or height == 0:
                logger.warning(f"Geçersiz image boyutları: {file_path}")
                return None
            
            # Pixel verilerini al
            pixels = preview_image.Pixels
            if pixels is None or len(pixels) == 0:
                logger.warning(f"Pixel verileri bulunamadı: {file_path}")
                return None
            
            # RGBA formatında PIL Image oluştur
            image = Image.new('RGBA', (width, height))
            
            # Pixel verilerini image'a yükle
            pixel_data = []
            for i in range(0, len(pixels), 4):
                if i + 3 < len(pixels):
                    # BGRA -> RGBA dönüşümü (Rhino genellikle BGRA kullanır)
                    b = pixels[i]
                    g = pixels[i + 1]
                    r = pixels[i + 2]
                    a = pixels[i + 3]
                    pixel_data.extend([r, g, b, a])
            
            if len(pixel_data) == width * height * 4:
                image = Image.frombytes('RGBA', (width, height), bytes(pixel_data))
                # RGB'ye dönüştür (şeffaflığı kaldır)
                if image.mode == 'RGBA':
                    background = Image.new('RGB', image.size, (255, 255, 255))
                    background.paste(image, mask=image.split()[-1])
                    image = background
                return image
            else:
                logger.warning(f"Pixel veri boyutu uyumsuz: {file_path}")
                return None
                
        except Exception as e:
            logger.error(f"Thumbnail çıkarma hatası ({file_path}): {str(e)}")
            return None

    # --------------------------------------------------
    # Fallback: Rhino.Inside ile Thumbnail okuma
    # --------------------------------------------------
    def _preview_via_rhinoinside(self, file_path, size=512):
        logger.debug("Rhino.Inside ile küçük resim alma girişimi...")
        """Rhino.Inside kullanarak ön-izleme resmi alır."""
        try:
            # Rhinoinside modülünü import et
            import rhinoinside
            rhinoinside.load()
            import Rhino
            file3dm = Rhino.FileIO.File3dm.Read(str(file_path))
            if file3dm is None:
                logger.debug("Rhino.FileIO.File3dm.Read None döndü")
                return None
                
            # Rhino.Inside API'de farklı preview alma yöntemleri dene
            bmp = None
            
            # Yöntem 1: GetPreviewImage parametresiz
            try:
                bmp = file3dm.GetPreviewImage()
                logger.debug("GetPreviewImage() (parametresiz) başarılı")
            except Exception as e1:
                logger.debug(f"GetPreviewImage() parametresiz başarısız: {e1}")
                
                # Yöntem 2: RenderSettings üzerinden
                try:
                    render_settings = file3dm.Settings.RenderSettings
                    if render_settings and hasattr(render_settings, 'PreviewImage'):
                        bmp = render_settings.PreviewImage
                        logger.debug("RenderSettings.PreviewImage başarılı")
                    else:
                        logger.debug("RenderSettings.PreviewImage bulunamadı")
                except Exception as e2:
                    logger.debug(f"RenderSettings.PreviewImage başarısız: {e2}")
                    
                    # Yöntem 3: Basit thumbnail property dene
                    try:
                        if hasattr(file3dm, 'Thumbnail'):
                            bmp = file3dm.Thumbnail
                            logger.debug("File3dm.Thumbnail başarılı")
                        else:
                            logger.debug("File3dm.Thumbnail property bulunamadı")
                    except Exception as e3:
                        logger.debug(f"File3dm.Thumbnail başarısız: {e3}")
            
            if bmp is None:
                logger.debug("Tüm Rhino.Inside yöntemleri başarısız")
                return None
            logger.debug("Rhino.Inside başarıyla preview aldı")
            # System.Drawing.Bitmap -> PIL Image
            from PIL import Image
            import tempfile
            import os
            
            # Geçici dosya kullanarak dönüştür
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                temp_path = temp_file.name
            
            try:
                # .NET Bitmap'i geçici dosyaya kaydet
                bmp.Save(temp_path)
                logger.debug(f"Bitmap geçici dosyaya kaydedildi: {temp_path}")
                
                # PIL Image olarak oku
                pil_image = Image.open(temp_path)
                logger.debug(f"PIL Image oluşturuldu: {pil_image.size}")
                
                # Memory'ye kopyala (dosya bağımlılığını kaldır)
                pil_copy = pil_image.copy()
                pil_image.close()
                
                # LLaVA analizi için boyutu optimize et (512x512 max)
                if pil_copy.size[0] > 512 or pil_copy.size[1] > 512:
                    pil_copy.thumbnail((512, 512), Image.Resampling.LANCZOS)
                    logger.debug(f"Görüntü boyutu optimize edildi: {pil_copy.size}")
                
                return pil_copy
                
            finally:
                # Geçici dosyayı temizle
                try:
                    os.unlink(temp_path)
                except:
                    pass
        except Exception as e:
            logger.debug(f"Rhino.Inside fallback hatası: {e}")
            return None

    # --------------------------------------------------
    # Fallback: Windows Shell üzerinden Thumbnail okuma
    # --------------------------------------------------
    def _preview_via_windows_shell(self, file_path, size=512):
        logger.debug("Windows shell thumbnail alma girişimi...")
        """Explorer'ın gösterdiği küçük resmi çeker (yalnızca Windows)."""
        try:
            import ctypes
            from ctypes import wintypes, byref
            from PIL import Image
            import tempfile
            
            # IExtractImage interface kullanarak thumbnail extraction
            # Bu yöntem daha güvenilir ve eski Windows sürümleriyle uyumlu
            
            # Windows API tanımları
            COINIT_APARTMENTTHREADED = 0x2
            CLSCTX_INPROC_SERVER = 0x1
            S_OK = 0
            
            # COM initialize
            ole32 = ctypes.windll.ole32
            ole32.CoInitializeEx(None, COINIT_APARTMENTTHREADED)
            
            try:
                # Geçici dosya oluştur (.bmp olarak)
                with tempfile.NamedTemporaryFile(suffix='.bmp', delete=False) as temp_file:
                    temp_path = temp_file.name
                
                # Windows shell thumbnail cache kullanarak thumbnail oluştur
                # Bu basit bir yaklaşım - sadece dosya uzantısını kontrol eder
                shell32 = ctypes.windll.shell32
                
                # SHGetFileInfo kullanarak icon/thumbnail al
                SHGFI_ICON = 0x100
                SHGFI_LARGEICON = 0x0
                SHGFI_SMALLICON = 0x1
                
                class SHFILEINFO(ctypes.Structure):
                    _fields_ = [
                        ("hIcon", wintypes.HICON),
                        ("iIcon", ctypes.c_int),
                        ("dwAttributes", wintypes.DWORD),
                        ("szDisplayName", wintypes.WCHAR * 260),
                        ("szTypeName", wintypes.WCHAR * 80),
                    ]
                
                shinfo = SHFILEINFO()
                res = shell32.SHGetFileInfoW(
                    file_path,
                    0,
                    byref(shinfo),
                    ctypes.sizeof(shinfo),
                    SHGFI_ICON | SHGFI_LARGEICON
                )
                
                if res and shinfo.hIcon:
                    # Icon'u bitmap'e dönüştür
                    user32 = ctypes.windll.user32
                    gdi32 = ctypes.windll.gdi32
                    
                    # Icon bilgilerini al
                    class ICONINFO(ctypes.Structure):
                        _fields_ = [
                            ("fIcon", wintypes.BOOL),
                            ("xHotspot", wintypes.DWORD),
                            ("yHotspot", wintypes.DWORD),
                            ("hbmMask", wintypes.HBITMAP),
                            ("hbmColor", wintypes.HBITMAP),
                        ]
                    
                    iconinfo = ICONINFO()
                    if user32.GetIconInfo(shinfo.hIcon, byref(iconinfo)):
                        # Bitmap bilgilerini al
                        class BITMAP(ctypes.Structure):
                            _fields_ = [
                                ("bmType", wintypes.LONG),
                                ("bmWidth", wintypes.LONG),
                                ("bmHeight", wintypes.LONG),
                                ("bmWidthBytes", wintypes.LONG),
                                ("bmPlanes", wintypes.WORD),
                                ("bmBitsPixel", wintypes.WORD),
                                ("bmBits", wintypes.LPVOID),
                            ]
                        
                        bm = BITMAP()
                        if gdi32.GetObjectW(iconinfo.hbmColor, ctypes.sizeof(bm), byref(bm)):
                            # Basit bir thumbnail oluştur - bu durumda sadece None döndürelim
                            # çünkü icon extraction karmaşık ve 3dm dosyaları için yeterli değil
                            logger.debug("Shell icon bulundu ama 3dm thumbnail'i için uygun değil")
                    
                    # Icon'u temizle
                    user32.DestroyIcon(shinfo.hIcon)
                
                # Geçici dosyayı temizle
                try:
                    os.unlink(temp_path)
                except:
                    pass
                    
                logger.debug("Windows shell thumbnail başarısız - 3dm dosyası için uygun metod bulunamadı")
                return None
                
            finally:
                ole32.CoUninitialize()
                
        except Exception as e:
            logger.debug(f"Windows shell fallback hatası: {e}")
            return None
    
    def image_to_base64(self, image):
        """
        PIL Image'ı base64 string'e dönüştürür
        """
        try:
            # Image'ı bytes'a dönüştür
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG', quality=85)
            buffer.seek(0)
            
            # Base64'e encode et
            image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            return image_base64
        except Exception as e:
            logger.error(f"Base64 dönüştürme hatası: {str(e)}")
            return None
    
    def save_thumbnail_for_debug(self, image, filename):
        """
        Debug için thumbnail'i dosyaya kaydet
        """
        try:
            debug_path = os.path.join(self.temp_dir, f"debug_{filename}.jpg")
            image.save(debug_path, 'JPEG')
            logger.debug(f"Debug thumbnail kaydedildi: {debug_path}")
            return debug_path
        except Exception as e:
            logger.error(f"Debug kaydetme hatası: {str(e)}")
            return None
    
    def cleanup(self):
        """
        Geçici dosyaları temizle
        """
        try:
            import shutil
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        except:
            pass

# Test fonksiyonu
def test_thumbnail_extraction(file_path):
    """
    Thumbnail çıkarma işlemini test et
    """
    extractor = ThumbnailExtractor()
    
    logger.info(f"Test ediliyor: {file_path}")
    
    # Thumbnail çıkar
    thumbnail = extractor.extract_thumbnail_from_3dm(file_path)
    
    if thumbnail:
        logger.info(f"✓ Thumbnail başarıyla çıkarıldı: {thumbnail.size}")
        
        # Debug için kaydet
        debug_path = extractor.save_thumbnail_for_debug(thumbnail, "test")
        
        # Base64'e dönüştür
        base64_data = extractor.image_to_base64(thumbnail)
        if base64_data:
            logger.info(f"✓ Base64 dönüştürme başarılı: {len(base64_data)} karakter")
        else:
            logger.warning("✗ Base64 dönüştürme başarısız")
    else:
        logger.warning("✗ Thumbnail çıkarılamadı")
    
    extractor.cleanup()

if __name__ == "__main__":
    # Test için örnek dosya yolu
    test_file = input("Test edilecek 3dm dosyasının yolunu girin: ")
    if os.path.exists(test_file):
        test_thumbnail_extraction(test_file)
    else:
        logger.error("Dosya bulunamadı!")

