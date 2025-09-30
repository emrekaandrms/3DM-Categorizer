import requests
import json
from pathlib import Path
from vocab_utils import translate_tag
import time
from typing import Optional, Dict, Any, List

class LlavaAnalyzer:
    def __init__(self, ollama_url: str = "http://localhost:11434", model_name: str = "llava"):
        self.ollama_url = ollama_url.rstrip('/')
        self.model_name = model_name
        
        # Mücevher ana kategorileri
        self.main_categories = [
            'Yüzük', 'Kolye', 'Küpe', 'Kolye Ucu', 'Bileklik'
        ]
        
        # Detaylı taglar - ürünün özelliklerini tanımlayan
        self.available_tags = {
            # Taş özellikleri
            'taş': ['taslı', 'elmas', 'zümrüt', 'safir', 'yakut', 'inci', 'kristal', 'ametist'],
            
            # Şekil ve desenler
            'şekil': ['kalpli', 'yuvarlak', 'kare', 'oval', 'damla', 'yıldız', 'çiçek', 'yaprak'],
            
            # Figürler ve semboller
            'figür': ['melek', 'StJudas', 'Meryem', 'İsa', 'haç', 'haçlı', 'nazar', 'anahtar', 'kilit'],
            
            # Hayvanlar
            'hayvan': ['kedi', 'köpek', 'kartal', 'panter', 'aslan', 'fil', 'kelebek', 'balık', 'kuş'],
            
            # Metaller
            'metal': ['altın', 'gümüş', 'platin', 'rose', 'bronz'],
            
            # Tarzlar
            'tarz': ['vintage', 'modern', 'klasik', 'etnik', 'minimalist', 'gotik'],
            
            # Özel desenler
            'desen': ['örgülü', 'zincirli', 'spiral', 'geometrik', 'çizgili', 'noktalı']
        }
    
    def test_connection(self) -> tuple[bool, str]:
        """
        Ollama bağlantısını test et
        Returns: (success, message)
        """
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=10)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [model['name'] for model in models]
                
                if self.model_name in model_names:
                    return True, f"Bağlantı başarılı. Model '{self.model_name}' mevcut."
                else:
                    available_models = ', '.join(model_names)
                    return False, f"Model '{self.model_name}' bulunamadı. Mevcut modeller: {available_models}"
            else:
                return False, f"HTTP {response.status_code}: {response.text}"
        except requests.exceptions.ConnectionError:
            return False, "Ollama sunucusuna bağlanılamadı. Ollama'nın çalıştığından emin olun."
        except requests.exceptions.Timeout:
            return False, "Bağlantı zaman aşımına uğradı."
        except Exception as e:
            return False, f"Beklenmeyen hata: {str(e)}"
    
    def analyze_jewelry(self, image_base64: str, attempt=1, max_attempts=2) -> Optional[Dict[str, Any]]:
        """
        Mücevher görüntüsünü analiz et ve kategori + taglar döndür
        Returns: {"category": "Kolye Ucu", "tags": ["StJudas", "Haçlı", "gümüş"]}
        """
        if not image_base64:
            return None
        
        print(f"🔄 Analiz Girişimi {attempt}/{max_attempts}")
        
        # Mücevher analizi için ultra-spesifik prompt
        if attempt == 1:
            prompt = f"""This is a 3D jewelry design file. Answer these 4 simple questions STRICTLY and CONSISTENTLY:

1) WHAT TYPE OF JEWELRY IS THIS?
Choose ONE: Yüzük (ring) / Kolye Ucu (pendant) / Küpe (earring) / Kolye (necklace) / Bileklik (bracelet)

2) DOES IT HAVE GEMSTONES?
Answer: Yes or No

3) DESCRIBE THIS JEWELRY IN EXACTLY 3 SINGLE WORDS (ENGLISH)
List the main themes/figures/designs you CLEARLY see. Exactly 3 single words.
Guidance:
- If gemstones present: include one word about stone style (e.g., solitaire, pave, gemstone)
- Include the dominant figure/symbol (e.g., cross, heart, cat, eagle, butterfly)
- Include a distinguishing attribute (e.g., engraved, spiked, hollow, double, mini, bold)
Examples: heart, cross, cat, lion, butterfly, angel, star, flower, plain
Do NOT invent. Only what is visibly present.

4) HOW CONFIDENT ARE YOU?
Give a percentage (0-100%)

IMPORTANT:
- This is attempt #{attempt}
- Be precise and avoid generic/overused words

OUTPUT JSON (STRICT KEYS):
{{
  "category": "jewelry_type",
  "has_gems": "yes_or_no",
  "descriptions": ["word1", "word2", "word3"],  
  "confidence": 85
}}"""
        else:
            prompt = f"""SECOND LOOK (Attempt #{attempt}):

Re-analyze with a different perspective.

1) JEWELRY TYPE: Yüzük / Kolye Ucu / Küpe / Kolye / Bileklik?
2) GEMSTONES: Yes or No?
3) NEW DESCRIPTIONS (EXACTLY 3 SINGLE WORDS):
   Provide 3 single words different than before. 
   Include dominant figure, stone style if any (solitaire/pave/gemstone), and a distinguishing attribute.
4) CONFIDENCE: 0-100%

OUTPUT JSON:
{{
  "category": "jewelry_type",
  "has_gems": "yes_or_no",
  "descriptions": ["new_word1", "new_word2", "new_word3"],
  "confidence": 75
}}"""
        
        try:
            # Ollama API'ye istek gönder
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "images": [image_base64],
                "stream": False,
                "options": {
                    "temperature": 0.6 if attempt > 1 else 0.3,  # İkinci denemede daha yaratık ol
                    "top_p": 0.9,   # Daha fazla çeşitlilik için
                    "top_k": 40,    # Daha fazla seçenek - tekrarları önle
                    "repeat_penalty": 1.2,  # Tekrarları güçlü şekilde önle
                    "num_predict": 200,  # Basit cevap için kısa
                    "num_ctx": 4096,    # 34B'nin context window'unu kullan
                    "seed": None  # Her seferinde farklı seed kullan
                }
            }
            
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=180  # Çok daha uzun süre - 3 dakika
            )
            
            if response.status_code == 200:
                result = response.json()
                raw_response = result.get('response', '').strip()
                
                # DEBUG: Raw response'u logla
                print(f"🔍 LLaVA Raw Response: {raw_response}")
                
                # JSON yanıtını parse et
                parsed_result = self.parse_jewelry_response(raw_response)
                
                # DEBUG: Parse sonucunu logla  
                print(f"📊 Parsed Result: {parsed_result}")
                
                # Eğer sadece "sade" etiketi varsa ve henüz max attempt'e ulaşmadıysak tekrar dene
                if (parsed_result and 
                    parsed_result.get('tags') == ['sade'] and 
                    attempt < max_attempts):
                    print(f"⚠️ Sadece 'sade' etiketi bulundu, tekrar deneniyor...")
                    return self.analyze_jewelry(image_base64, attempt + 1, max_attempts)
                
                return parsed_result
            else:
                print(f"API hatası: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.Timeout:
            print("Analiz zaman aşımına uğradı")
            return None
        except Exception as e:
            print(f"Analiz hatası: {str(e)}")
            return None
    
    def parse_jewelry_response(self, raw_response: str) -> Dict[str, Any]:
        """
        Ham yanıtı parse ederek kategori ve tagları çıkar
        """
        try:
            # JSON parse etmeyi dene
            if '{' in raw_response and '}' in raw_response:
                # JSON kısmını çıkar
                start_idx = raw_response.find('{')
                end_idx = raw_response.rfind('}') + 1
                json_str = raw_response[start_idx:end_idx]
                
                result = json.loads(json_str)
                
                # Kategoriyi doğrula
                category = result.get('category', 'Diğer')
                if category not in self.main_categories:
                    category = self.find_closest_category(category)
                
                # Yeni format: descriptions list (up to 3 words)
                # descriptions, tags veya description alanlarından en fazla 3 kelime çıkar
                descriptions = result.get('descriptions', [])
                tags_field = result.get('tags', [])
                description_str = result.get('description', '')
                merged: list[str] = []
                if isinstance(descriptions, str):
                    descriptions = [descriptions]
                if isinstance(tags_field, str):
                    tags_field = [tags_field]
                if descriptions:
                    merged.extend(descriptions)
                if tags_field:
                    merged.extend(tags_field)
                if description_str:
                    # virgül veya boşluğa göre böl, tek kelimeleri al
                    for token in description_str.replace(',', ' ').split():
                        merged.append(token)
                # normalize
                normalized = []
                for x in merged:
                    s = str(x).strip().lower()
                    if s and s not in normalized:
                        normalized.append(s)
                # ilk 3
                descriptions = normalized[:3]
                has_gems = result.get('has_gems', 'no').lower().strip()
                
                # Tag listesi oluştur (EN AZ 3 kelime zorunluluğu)
                tags_en: list[str] = []
                # 1) taşlı bilgisi
                if has_gems in ['yes', 'evet', 'var'] and 'tasli' not in tags_en:
                    tags_en.append('tasli')
                # 2) descriptions'dan net olanları ekle
                for w in descriptions:
                    if w and w not in ['plain', 'sade', 'simple', 'basic'] and w not in tags_en:
                        tags_en.append(w)
                    if len(tags_en) >= 3:
                        break
                # 3) hala 3 değilse, ayırıcı nitelik eklemeye çalış (heuristic)
                filler_candidates = ['solitaire', 'pave', 'gemstone', 'engraved', 'hollow', 'double', 'mini', 'bold']
                for f in filler_candidates:
                    if len(tags_en) >= 3:
                        break
                    if f not in tags_en:
                        tags_en.append(f)
                # 4) en kötü durumda doldur
                while len(tags_en) < 3:
                    tags_en.append('plain')
                
                # TR çeviri (kanonik, çakışmaları temizle)
                tags_tr: list[str] = []
                seen_tr: set[str] = set()
                for e in tags_en:
                    tr = translate_tag(e)
                    if tr and tr not in seen_tr:
                        seen_tr.add(tr)
                        tags_tr.append(tr)
                # En az 3 tag TR tarafında da garanti et
                filler_candidates = ['solitaire', 'pave', 'gemstone', 'engraved', 'hollow', 'double', 'mini', 'bold']
                for f in filler_candidates:
                    if len(tags_tr) >= 3:
                        break
                    tr = translate_tag(f)
                    if tr and tr not in seen_tr:
                        seen_tr.add(tr)
                        tags_tr.append(tr)
                conf = result.get('confidence', 100)
                flag = "low_conf" if isinstance(conf, (int, float)) and conf < 70 else "ok"
                
                print(f"🏷️  LLaVA Dedi: {descriptions} | Taşlı: {has_gems} | Tags: {tags_en}")
                
                return {
                    "category": category,
                    "tags_en": tags_en,
                    "tags_tr": tags_tr,
                    "confidence": conf,
                    "flag": flag,
                    "descriptions": descriptions
                }
        except json.JSONDecodeError:
            pass
        
        # JSON parse edemezse text analizi yap
        return self.fallback_text_analysis(raw_response)
    
    def find_closest_category(self, category_text: str) -> str:
        """
        En yakın ana kategoriyi bul
        """
        category_text = category_text.lower()
        
        # Doğrudan eşleşme
        for cat in self.main_categories:
            if cat.lower() in category_text:
                return cat
        
        # Kısmi eşleşmeler
        if any(word in category_text for word in ['yüzük', 'ring']):
            return 'Yüzük'
        elif any(word in category_text for word in ['kolye', 'necklace']):
            return 'Kolye'
        elif any(word in category_text for word in ['küpe', 'earring']):
            return 'Küpe'
        elif any(word in category_text for word in ['uç', 'pendant', 'charm']):
            return 'Kolye Ucu'
        elif any(word in category_text for word in ['bileklik', 'bracelet']):
            return 'Bileklik'
        
        return 'Kolye Ucu'  # Varsayılan (kullanıcının çoğu ürünü bu)
    
    def validate_tags(self, tags: List[str]) -> List[str]:
        """
        Tagları doğrula ve temizle - Sıkı validasyon
        """
        validated = []
        all_valid_tags = []
        
        # Tüm geçerli tagları topla
        for tag_group in self.available_tags.values():
            all_valid_tags.extend(tag_group)
        
        # Yasaklı genel etiketler
        forbidden_tags = ['etiket1', 'etiket2', 'etiket3', 'ediket2', 'ball', 'basket', 'net', 
                         'backboard', 'rim', 'category', 'ana_kategori', 'görünen_özellik1', 
                         'görünen_özellik2', 'etiket', 'tag', 'kategori_adi', 'özellik1', 'özellik2']
        
        # "Sade" etiketini engellemek için kontrol (çok kolay vermiyor olabilir)
        has_meaningful_tags = False
        
        # Taş grupları - aynı anda sadece 1 tane olabilir
        gem_tags = ['taslı', 'elmas', 'zümrüt', 'safir', 'yakut', 'inci', 'kristal', 'ametist']
        found_gem = None
        
        for tag in tags:
            tag = str(tag).strip().lower()
            if not tag or len(tag) < 2:
                continue
                
            # Yasaklı etiketleri filtrele
            if tag in forbidden_tags:
                continue
            
            # Taş kontrolü - sadece bir tane taş etiketi
            if tag in gem_tags:
                if found_gem is None:
                    found_gem = tag
                    validated.append(tag)
                continue
            
            # "Sade" etiketini özel olarak kontrol et
            if tag == 'sade':
                # Sade etiketini en sona bırak, başka etiket yoksa ekle
                continue
            
            # "kalpli" için özel kontrol - YENİ PROMPT'LA DENEYELİM
            if tag == 'kalpli':
                print(f"❤️  'kalpli' etiketi tespit edildi - yeni prompt ile kontrol ediliyor")
                if tag not in validated:
                    validated.append(tag)
                    has_meaningful_tags = True
                continue
            
            # Geçerli etiket kontrolü
            if tag in all_valid_tags:
                if tag not in validated:
                    validated.append(tag)
                    has_meaningful_tags = True
            else:
                # Kısmi eşleşme (dikkatli)
                found_match = False
                for valid_tag in all_valid_tags:
                    if len(valid_tag) > 3 and (tag in valid_tag or valid_tag in tag):
                        if valid_tag not in validated:
                            validated.append(valid_tag)
                            has_meaningful_tags = True
                            found_match = True
                        break
                
                # Hiçbir eşleşme yoksa ve mantıklı görünüyorsa ekle
                if not found_match and len(tag) > 3 and tag.isalpha():
                    # Sadece özel durumlar için (basketbol gibi)
                    if any(special in tag for special in ['basketbol', 'basket', 'spor']):
                        validated.append('basketbol')
                        has_meaningful_tags = True
                    elif tag not in validated:
                        validated.append(tag)
                        has_meaningful_tags = True
        
        # Eğer hiçbir anlamlı etiket yoksa "sade" ekle
        if not has_meaningful_tags and not validated:
            validated.append('sade')
        
        # Maksimum 3 etiket, taş varsa öncelik ver
        if found_gem and len(validated) > 3:
            non_gem_tags = [t for t in validated if t not in gem_tags]
            validated = [found_gem] + non_gem_tags[:2]
        
        return validated[:3]  # Maksimum 3 etiket
    
    def fallback_text_analysis(self, text: str) -> Dict[str, Any]:
        """
        JSON parse edilemezse text analizi yap
        """
        text = text.lower()
        
        # Kategori bul
        category = self.find_closest_category(text)
        
        # Tagları bul
        tags = []
        all_valid_tags = []
        for tag_group in self.available_tags.values():
            all_valid_tags.extend(tag_group)
        
        for tag in all_valid_tags:
            if tag in text and tag not in tags:
                tags.append(tag)
        
        tags_en = tags[:5]
        tags_tr = [translate_tag(t) for t in tags_en]
        return {
            "category": category,
            "tags_en": tags_en,
            "tags_tr": tags_tr,
            "confidence": 30,
            "flag": "low_conf"
        }
    
    # Geriye uyumluluk için eski metod
    def analyze_image(self, image_base64: str, custom_prompt: str = None) -> Optional[str]:
        """
        Geriye uyumluluk için - sadece kategori döndür
        """
        result = self.analyze_jewelry(image_base64)
        if result:
            return result.get('category', 'Diğer')
        return None

# Test fonksiyonu
def test_jewelry_analyzer():
    """
    Mücevher analyzer'ı test et
    """
    analyzer = LlavaAnalyzer()
    
    print("🔧 Mücevher Analiz Sistemi Test")
    print("=" * 50)
    print("Ollama bağlantısı test ediliyor...")
    success, message = analyzer.test_connection()
    print(f"Sonuç: {message}")
    
    if success:
        print("\n📊 Sistem Bilgileri:")
        print(f"Ana Kategoriler: {', '.join(analyzer.main_categories)}")
        print(f"Toplam Tag Grubu: {len(analyzer.available_tags)}")
        
        total_tags = sum(len(tags) for tags in analyzer.available_tags.values())
        print(f"Toplam Tag Sayısı: {total_tags}")
        
        print("\nTest için bir base64 görüntü ile analiz yapılıyor...")
        # Test için basit bir base64 görüntü
        test_image = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg=="
        
        result = analyzer.analyze_jewelry(test_image)
        print(f"Analiz sonucu: {result}")

if __name__ == "__main__":
    test_jewelry_analyzer()

