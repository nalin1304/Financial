import json
import os
import time
import requests
from pathlib import Path
import hashlib

# Try different translation libraries
try:
    from googletrans import Translator as GoogleTranslator
    GOOGLE_AVAILABLE = True
except:
    GOOGLE_AVAILABLE = False

try:
    from deep_translator import GoogleTranslator as DeepGoogleTranslator
    DEEP_TRANSLATOR_AVAILABLE = True
except:
    DEEP_TRANSLATOR_AVAILABLE = False

class EnhancedTranslationManager:
    def __init__(self):
        self.cache_file = Path("data/translation_cache.json")
        self.load_cache()
        self.init_translators()
        
        # Comprehensive language support
        self.supported_languages = {
            'en': 'English',
            'hi': 'हिंदी (Hindi)',
            'bn': 'বাংলা (Bengali)',
            'te': 'తెలుగు (Telugu)',
            'mr': 'मराठी (Marathi)',
            'ta': 'தமிழ் (Tamil)',
            'gu': 'ગુજરાતી (Gujarati)',
            'kn': 'ಕನ್ನಡ (Kannada)',
            'ml': 'മലയാളം (Malayalam)',
            'or': 'ଓଡ଼ିଆ (Odia)',
            'pa': 'ਪੰਜਾਬੀ (Punjabi)',
            'as': 'অসমীয়া (Assamese)',
            'ur': 'اردو (Urdu)',
            'sa': 'संस्कृत (Sanskrit)',
            'ne': 'नेपाली (Nepali)',
            'si': 'සිංහල (Sinhala)',
            'my': 'မြန်မာ (Myanmar)',
            'th': 'ไทย (Thai)',
            'vi': 'Tiếng Việt (Vietnamese)',
            'id': 'Bahasa Indonesia',
            'ms': 'Bahasa Melayu',
            'tl': 'Filipino',
            'km': 'ភាសាខ្មែរ (Khmer)',
            'lo': 'ລາວ (Lao)',
            'dz': 'རྫོང་ཁ (Dzongkha)'
        }
        
        # Financial terms dictionary for accurate translation
        self.financial_terms = self.load_financial_terms()
        
        print(f"✅ Enhanced translation initialized for {len(self.supported_languages)} languages")
    
    def init_translators(self):
        """Initialize available translators"""
        self.translators = []
        
        if GOOGLE_AVAILABLE:
            try:
                self.google_translator = GoogleTranslator()
                self.translators.append('google')
                print("✅ Google Translator initialized")
            except:
                pass
        
        if DEEP_TRANSLATOR_AVAILABLE:
            try:
                self.translators.append('deep_translator')
                print("✅ Deep Translator initialized")
            except:
                pass
        
        if not self.translators:
            print("⚠️ No translation services available - using offline mode")
    
    def load_cache(self):
        """Load translation cache"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    self.translation_cache = json.load(f)
            except:
                self.translation_cache = {}
        else:
            self.translation_cache = {}
    
    def save_cache(self):
        """Save translation cache"""
        os.makedirs(self.cache_file.parent, exist_ok=True)
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.translation_cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Failed to save translation cache: {e}")
    
    def load_financial_terms(self):
        """Load financial terms for accurate translation"""
        return {
            'en': {
                # Investment terms
                'investment': 'Investment',
                'mutual_fund': 'Mutual Fund',
                'sip': 'SIP (Systematic Investment Plan)',
                'stocks': 'Stocks',
                'shares': 'Shares',
                'portfolio': 'Portfolio',
                'returns': 'Returns',
                'nav': 'NAV (Net Asset Value)',
                'expense_ratio': 'Expense Ratio',
                'dividend': 'Dividend',
                'capital_gains': 'Capital Gains',
                
                # Banking terms
                'fixed_deposit': 'Fixed Deposit',
                'savings_account': 'Savings Account',
                'current_account': 'Current Account',
                'interest_rate': 'Interest Rate',
                'emi': 'EMI (Equated Monthly Installment)',
                'loan': 'Loan',
                'credit_score': 'Credit Score',
                'overdraft': 'Overdraft',
                
                # Tax terms
                'income_tax': 'Income Tax',
                'tax_deduction': 'Tax Deduction',
                'section_80c': 'Section 80C',
                'tds': 'TDS (Tax Deducted at Source)',
                'itr': 'ITR (Income Tax Return)',
                
                # Insurance terms
                'life_insurance': 'Life Insurance',
                'health_insurance': 'Health Insurance',
                'premium': 'Premium',
                'sum_assured': 'Sum Assured',
                'claim': 'Claim',
                
                # General financial terms
                'budget': 'Budget',
                'expenses': 'Expenses',
                'income': 'Income',
                'savings': 'Savings',
                'debt': 'Debt',
                'assets': 'Assets',
                'liabilities': 'Liabilities',
                'net_worth': 'Net Worth',
                'financial_planning': 'Financial Planning',
                'retirement_planning': 'Retirement Planning',
                'emergency_fund': 'Emergency Fund',
                'goal_setting': 'Goal Setting'
            },
            'hi': {
                # Investment terms
                'investment': 'निवेश',
                'mutual_fund': 'म्यूचुअल फंड',
                'sip': 'SIP (व्यवस्थित निवेश योजना)',
                'stocks': 'स्टॉक्स',
                'shares': 'शेयर्स',
                'portfolio': 'पोर्टफोलियो',
                'returns': 'रिटर्न्स',
                'nav': 'NAV (नेट एसेट वैल्यू)',
                'expense_ratio': 'व्यय अनुपात',
                'dividend': 'लाभांश',
                'capital_gains': 'पूंजीगत लाभ',
                
                # Banking terms
                'fixed_deposit': 'सावधि जमा',
                'savings_account': 'बचत खाता',
                'current_account': 'चालू खाता',
                'interest_rate': 'ब्याज दर',
                'emi': 'EMI (समान मासिक किस्त)',
                'loan': 'ऋण',
                'credit_score': 'क्रेडिट स्कोर',
                'overdraft': 'ओवरड्राफ्ट',
                
                # Tax terms
                'income_tax': 'आयकर',
                'tax_deduction': 'कर कटौती',
                'section_80c': 'धारा 80C',
                'tds': 'TDS (स्रोत पर काटा गया कर)',
                'itr': 'ITR (आयकर रिटर्न)',
                
                # Insurance terms
                'life_insurance': 'जीवन बीमा',
                'health_insurance': 'स्वास्थ्य बीमा',
                'premium': 'प्रीमियम',
                'sum_assured': 'बीमित राशि',
                'claim': 'दावा',
                
                # General financial terms
                'budget': 'बजट',
                'expenses': 'व्यय',
                'income': 'आय',
                'savings': 'बचत',
                'debt': 'कर्ज',
                'assets': 'संपत्ति',
                'liabilities': 'देनदारियां',
                'net_worth': 'कुल संपत्ति',
                'financial_planning': 'वित्तीय योजना',
                'retirement_planning': 'सेवानिवृत्ति योजना',
                'emergency_fund': 'आपातकालीन फंड',
                'goal_setting': 'लक्ष्य निर्धारण'
            }
        }
    
    def get_cache_key(self, text, source_lang, target_lang):
        """Generate cache key for translation"""
        content = f"{text}|{source_lang}|{target_lang}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def translate_text(self, text, target_language, source_language='en'):
        """Translate text with caching and fallbacks"""
        if not text or target_language == source_language:
            return text
        
        # Check cache first
        cache_key = self.get_cache_key(text, source_language, target_language)
        if cache_key in self.translation_cache:
            return self.translation_cache[cache_key]
        
        # Try financial terms translation first
        financial_translation = self.translate_financial_terms(text, target_language, source_language)
        if financial_translation != text:
            self.translation_cache[cache_key] = financial_translation
            self.save_cache()
            return financial_translation
        
        # Try available translators
        translated_text = text
        
        for translator_name in self.translators:
            try:
                if translator_name == 'google' and hasattr(self, 'google_translator'):
                    result = self.google_translator.translate(text, dest=target_language, src=source_language)
                    translated_text = result.text
                    break
                elif translator_name == 'deep_translator':
                    translator = DeepGoogleTranslator(source=source_language, target=target_language)
                    translated_text = translator.translate(text)
                    break
            except Exception as e:
                print(f"Translation error with {translator_name}: {e}")
                continue
        
        # Cache the result
        self.translation_cache[cache_key] = translated_text
        self.save_cache()
        
        return translated_text
    
    def translate_financial_terms(self, text, target_language, source_language='en'):
        """Translate financial terms accurately"""
        if source_language not in self.financial_terms or target_language not in self.financial_terms:
            return text
        
        source_terms = self.financial_terms[source_language]
        target_terms = self.financial_terms[target_language]
        
        translated_text = text.lower()
        
        # Replace financial terms
        for term_key in source_terms:
            if term_key in target_terms:
                source_term = source_terms[term_key].lower()
                target_term = target_terms[term_key]
                
                if source_term in translated_text:
                    translated_text = translated_text.replace(source_term, target_term)
        
        return translated_text if translated_text != text.lower() else text
    
    def batch_translate(self, texts, target_language, source_language='en'):
        """Translate multiple texts efficiently"""
        if not texts:
            return []
        
        translated_texts = []
        
        for text in texts:
            translated = self.translate_text(text, target_language, source_language)
            translated_texts.append(translated)
            time.sleep(0.1)  # Rate limiting
        
        return translated_texts
    
    def get_supported_languages(self):
        """Get supported languages"""
        return self.supported_languages
    
    def detect_language(self, text):
        """Detect language of text"""
        if not text or not self.translators:
            return 'en'
        
        try:
            if 'google' in self.translators and hasattr(self, 'google_translator'):
                result = self.google_translator.detect(text)
                return result.lang
        except:
            pass
        
        # Fallback: simple detection based on script
        if any(ord(char) > 127 for char in text):
            # Non-ASCII characters detected
            if any(ord(char) in range(0x0900, 0x097F) for char in text):
                return 'hi'  # Devanagari script
            elif any(ord(char) in range(0x0980, 0x09FF) for char in text):
                return 'bn'  # Bengali script
            elif any(ord(char) in range(0x0C00, 0x0C7F) for char in text):
                return 'te'  # Telugu script
            elif any(ord(char) in range(0x0B80, 0x0BFF) for char in text):
                return 'ta'  # Tamil script
        
        return 'en'  # Default to English
    
    def get_translation_confidence(self, original_text, translated_text):
        """Get confidence score for translation quality"""
        if not original_text or not translated_text:
            return 0.0
        
        # Simple confidence based on length similarity and character diversity
        length_ratio = min(len(translated_text), len(original_text)) / max(len(translated_text), len(original_text))
        
        # Check if translation looks reasonable (not just repeated characters)
        char_diversity = len(set(translated_text.lower())) / len(translated_text) if translated_text else 0
        
        confidence = (length_ratio * 0.7) + (char_diversity * 0.3)
        return min(1.0, confidence)
    
    def translate_ui_elements(self, ui_texts, target_language):
        """Translate UI elements with context"""
        ui_translations = {
            'en': {
                'login': 'Login',
                'register': 'Register',
                'dashboard': 'Dashboard',
                'portfolio': 'Portfolio',
                'transactions': 'Transactions',
                'budget': 'Budget',
                'goals': 'Goals',
                'settings': 'Settings',
                'logout': 'Logout',
                'save': 'Save',
                'cancel': 'Cancel',
                'submit': 'Submit',
                'edit': 'Edit',
                'delete': 'Delete',
                'add': 'Add',
                'search': 'Search',
                'filter': 'Filter',
                'sort': 'Sort',
                'export': 'Export',
                'import': 'Import',
                'help': 'Help',
                'about': 'About',
                'contact': 'Contact',
                'privacy': 'Privacy Policy',
                'terms': 'Terms & Conditions'
            },
            'hi': {
                'login': 'लॉगिन',
                'register': 'पंजीकरण',
                'dashboard': 'डैशबोर्ड',
                'portfolio': 'पोर्टफोलियो',
                'transactions': 'लेन-देन',
                'budget': 'बजट',
                'goals': 'लक्ष्य',
                'settings': 'सेटिंग्स',
                'logout': 'लॉगआउट',
                'save': 'सेव करें',
                'cancel': 'रद्द करें',
                'submit': 'जमा करें',
                'edit': 'संपादित करें',
                'delete': 'हटाएं',
                'add': 'जोड़ें',
                'search': 'खोजें',
                'filter': 'फ़िल्टर',
                'sort': 'क्रमबद्ध करें',
                'export': 'निर्यात',
                'import': 'आयात',
                'help': 'सहायता',
                'about': 'के बारे में',
                'contact': 'संपर्क',
                'privacy': 'गोपनीयता नीति',
                'terms': 'नियम और शर्तें'
            }
        }
        
        if target_language in ui_translations:
            translations = ui_translations[target_language]
            return {key: translations.get(key, self.translate_text(text, target_language)) 
                   for key, text in ui_texts.items()}
        else:
            return {key: self.translate_text(text, target_language) 
                   for key, text in ui_texts.items()}