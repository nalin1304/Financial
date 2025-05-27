import json
import os
from pathlib import Path
import re

# Translation libraries with fallbacks
TRANSLATION_AVAILABLE = False
TTS_AVAILABLE = False
STT_AVAILABLE = False

try:
    from deep_translator import GoogleTranslator
    TRANSLATION_AVAILABLE = True
    TRANSLATION_METHOD = 'deep_translator'
    print("✅ Using deep-translator for translation")
except ImportError:
    print("⚠️ Translation library not available - using offline mode")
    TRANSLATION_METHOD = 'offline'

try:
    import pyttsx3
    TTS_AVAILABLE = True
    print("✅ Text-to-speech available")
except ImportError:
    print("⚠️ Text-to-speech not available")

try:
    import speech_recognition as sr
    STT_AVAILABLE = True
    print("✅ Speech recognition available")
except ImportError:
    print("⚠️ Speech recognition not available")

class LanguageManager:
    def __init__(self):
        self.current_language = 'hi'  # Default to Hindi for rural users
        
        # All 25 Indian languages
        self.supported_languages = {
            'hi': 'हिंदी (Hindi)',
            'en': 'English',
            'bn': 'বাংলা (Bengali)',
            'te': 'తెలుగు (Telugu)',
            'mr': 'मराठी (Marathi)',
            'ta': 'தமிழ் (Tamil)',
            'gu': 'ગુજરાતી (Gujarati)',
            'kn': 'ಕನ್ನಡ (Kannada)',
            'ml': 'മലയാളം (Malayalam)',
            'pa': 'ਪੰਜਾਬੀ (Punjabi)',
            'or': 'ଓଡ଼ିଆ (Odia)',
            'as': 'অসমীয়া (Assamese)',
            'ur': 'اردو (Urdu)',
            'mai': 'मैथिली (Maithili)',
            'sat': 'संताली (Santali)',
            'ks': 'کٲشُر (Kashmiri)',
            'ne': 'नेपाली (Nepali)',
            'sd': 'سنڌي (Sindhi)',
            'kok': 'कोंकणी (Konkani)',
            'doi': 'डोगरी (Dogri)',
            'mni': 'মৈতৈলোন্ (Manipuri)',
            'bodo': 'बड़ो (Bodo)',
            'sck': 'संस्कृतम् (Sanskrit)',
            'raj': 'राजस्थानी (Rajasthani)',
            'bh': 'भोजपुरी (Bhojpuri)'
        }
        
        # Initialize components
        self.translator = None
        self.tts_engine = None
        self.recognizer = None
        self.microphone = None
        
        self.init_translation()
        self.init_tts()
        self.init_stt()
        
        # Load comprehensive offline translations
        self.load_rural_translations()
        
        print(f"🌐 Language Manager initialized with {len(self.supported_languages)} Indian languages")
    
    def init_translation(self):
        """Initialize translation service"""
        if TRANSLATION_AVAILABLE:
            try:
                # Deep translator is initialized per request
                print("✅ Translation service ready")
            except Exception as e:
                print(f"⚠️ Translation initialization failed: {e}")
    
    def init_tts(self):
        """Initialize text-to-speech"""
        if TTS_AVAILABLE:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)
                self.tts_engine.setProperty('volume', 0.8)
                
                # Try to set Hindi voice if available
                voices = self.tts_engine.getProperty('voices')
                for voice in voices:
                    if 'hindi' in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
                
                print("✅ TTS engine initialized")
            except Exception as e:
                print(f"⚠️ TTS initialization failed: {e}")
                self.tts_engine = None
    
    def init_stt(self):
        """Initialize speech-to-text"""
        if STT_AVAILABLE:
            try:
                self.recognizer = sr.Recognizer()
                self.microphone = sr.Microphone()
                print("✅ STT initialized")
            except Exception as e:
                print(f"⚠️ STT initialization failed: {e}")
                self.recognizer = None
                self.microphone = None
    
    def load_rural_translations(self):
        """Load comprehensive offline translations for rural context"""
        self.offline_translations = {
            'en': {
                # Basic UI
                'app_title': 'Rural Financial Advisor',
                'login': 'Login',
                'register': 'Register',
                'username': 'Username',
                'password': 'Password',
                'email': 'Email',
                'phone': 'Phone Number',
                'logout': 'Logout',
                
                # Dashboard
                'dashboard': 'Dashboard',
                'overview': 'Overview',
                'portfolio': 'Portfolio',
                'transactions': 'Transactions',
                'budget': 'Budget',
                'goals': 'Goals',
                'chat': 'Chat Assistant',
                'learning': 'Learning',
                'settings': 'Settings',
                
                # Rural specific
                'kisan': 'Farmer',
                'kheti': 'Farming',
                'fasal': 'Crop',
                'mandi': 'Market',
                'beej': 'Seeds',
                'khaad': 'Fertilizer',
                'sinchai': 'Irrigation',
                'kisan_credit': 'Kisan Credit Card',
                'pm_kisan': 'PM-KISAN Scheme',
                'crop_insurance': 'Crop Insurance',
                'msp': 'Minimum Support Price',
                'agriculture_loan': 'Agriculture Loan',
                
                # Financial terms
                'savings': 'Savings',
                'expense': 'Expense',
                'income': 'Income',
                'investment': 'Investment',
                'loan': 'Loan',
                'interest': 'Interest',
                'emi': 'EMI',
                'insurance': 'Insurance',
                'scheme': 'Scheme',
                'subsidy': 'Subsidy',
                
                
                'welcome': 'Welcome',
                'hello': 'Hello',
                'thank_you': 'Thank you',
                'yes': 'Yes',
                'no': 'No',
                'help': 'Help',
                'save': 'Save',
                'cancel': 'Cancel',
                'submit': 'Submit',
                'back': 'Back',
                'next': 'Next',
                'finish': 'Finish'
            },
            'hi': {
                # Basic UI
                'app_title': 'ग्रामीण वित्तीय सलाहकार',
                'login': 'लॉगिन',
                'register': 'पंजीकरण',
                'username': 'उपयोगकर्ता नाम',
                'password': 'पासवर्ड',
                'email': 'ईमेल',
                'phone': 'फोन नंबर',
                'logout': 'लॉगआउट',
                
                # Dashboard
                'dashboard': 'डैशबोर्ड',
                'overview': 'अवलोकन',
                'portfolio': 'पोर्टफोलियो',
                'transactions': 'लेन-देन',
                'budget': 'बजट',
                'goals': 'लक्ष्य',
                'chat': 'चैट सहायक',
                'learning': 'सीखना',
                'settings': 'सेटिंग्स',
                
                # Rural specific
                'kisan': 'किसान',
                'kheti': 'खेती',
                'fasal': 'फसल',
                'mandi': 'मंडी',
                'beej': 'बीज',
                'khaad': 'खाद',
                'sinchai': 'सिंचाई',
                'kisan_credit': 'किसान क्रेडिट कार्ड',
                'pm_kisan': 'पीएम-किसान योजना',
                'crop_insurance': 'फसल बीमा',
                'msp': 'न्यूनतम समर्थन मूल्य',
                'agriculture_loan': 'कृषि ऋण',
                
                # Financial terms
                'savings': 'बचत',
                'expense': 'खर्च',
                'income': 'आय',
                'investment': 'निवेश',
                'loan': 'ऋण',
                'interest': 'ब्याज',
                'emi': 'ईएमआई',
                'insurance': 'बीमा',
                'scheme': 'योजना',
                'subsidy': 'सब्सिडी',
                
                # Common phrases
                'welcome': 'स्वागत है',
                'hello': 'नमस्ते',
                'thank_you': 'धन्यवाद',
                'yes': 'हाँ',
                'no': 'नहीं',
                'help': 'मदद',
                'save': 'सहेजें',
                'cancel': 'रद्द करें',
                'submit': 'जमा करें',
                'back': 'वापस',
                'next': 'अगला',
                'finish': 'समाप्त'
            },
            'bn': {
                'app_title': 'গ্রামীণ আর্থিক উপদেষ্টা',
                'login': 'লগইন',
                'register': 'নিবন্ধন',
                'username': 'ব্যবহারকারীর নাম',
                'password': 'পাসওয়ার্ড',
                'dashboard': 'ড্যাশবোর্ড',
                'kisan': 'কৃষক',
                'kheti': 'চাষাবাদ',
                'fasal': 'ফসল',
                'savings': 'সঞ্চয়',
                'loan': 'ঋণ',
                'welcome': 'স্বাগতম'
            },
            'te': {
                'app_title': 'గ్రామీణ ఆర్థిక సలహాదారు',
                'login': 'లాగిన్',
                'register': 'నమోదు',
                'username': 'వినియోగదారు పేరు',
                'password': 'పాస్‌వర్డ్',
                'dashboard': 'డాష్‌బోర్డ్',
                'kisan': 'రైతు',
                'kheti': 'వ్యవసాయం',
                'fasal': 'పంట',
                'savings': 'పొదుపు',
                'loan': 'రుణం',
                'welcome': 'స్వాగతం'
            },
            'mr': {
                'app_title': 'ग्रामीण आर्थिक सल्लागार',
                'login': 'लॉगिन',
                'register': 'नोंदणी',
                'username': 'वापरकर्ता नाव',
                'password': 'पासवर्ड',
                'dashboard': 'डॅशबोर्ड',
                'kisan': 'शेतकरी',
                'kheti': 'शेती',
                'fasal': 'पीक',
                'savings': 'बचत',
                'loan': 'कर्ज',
                'welcome': 'स्वागत'
            },
            'ta': {
                'app_title': 'கிராமப்புற நிதி ஆலோசகர்',
                'login': 'உள்நுழைய',
                'register': 'பதிவு',
                'username': 'பயனர் பெயர்',
                'password': 'கடவுச்சொல்',
                'dashboard': 'டாஷ்போர்டு',
                'kisan': 'விவசாயி',
                'kheti': 'விவசாயம்',
                'fasal': 'பயிர்',
                'savings': 'சேமிப்பு',
                'loan': 'கடன்',
                'welcome': 'வரவேற்பு'
            }
            # Add more languages as needed
        }
        
        # Add remaining languages with basic translations
        for lang_code in self.supported_languages:
            if lang_code not in self.offline_translations:
                self.offline_translations[lang_code] = self.offline_translations['en'].copy()
    
    def translate_text(self, text, target_language, source_language='en'):
        """Translate text with multiple fallback methods"""
        if not text or target_language == source_language:
            return text
        
        # First try offline translations
        offline_result = self.get_offline_translation(text, target_language, source_language)
        if offline_result != text:
            return offline_result
        
        # If online translation is available, try it
        if TRANSLATION_AVAILABLE:
            try:
                translator = GoogleTranslator(source=source_language, target=target_language)
                return translator.translate(text)
            except Exception as e:
                print(f"Online translation failed: {e}")
        
        # Fallback to offline
        return offline_result
    
    def get_offline_translation(self, text, target_language, source_language='en'):
        """Get offline translation for common terms"""
        text_lower = text.lower().strip()
        
        # Check if we have offline translation
        if target_language in self.offline_translations:
            target_dict = self.offline_translations[target_language]
            
            # Direct lookup
            for key, value in self.offline_translations['en'].items():
                if value.lower() == text_lower and key in target_dict:
                    return target_dict[key]
            
            # Check by key
            if text_lower.replace(' ', '_') in target_dict:
                return target_dict[text_lower.replace(' ', '_')]
        
        return text
    
    def get_text(self, key, language=None):
        """Get translated text for UI elements"""
        if language is None:
            language = self.current_language
        
        if language in self.offline_translations and key in self.offline_translations[language]:
            return self.offline_translations[language][key]
        elif key in self.offline_translations['en']:
            text = self.offline_translations['en'][key]
            return self.translate_text(text, language)
        else:
            return key.replace('_', ' ').title()
    
    def speak_text(self, text, language=None):
        """Convert text to speech"""
        if not self.tts_engine:
            print(f"🔊 Would speak: {text}")
            return
        
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            print(f"TTS error: {e}")
    
    def listen_speech(self, language=None, timeout=5):
        """Convert speech to text"""
        if not self.recognizer or not self.microphone:
            print("🎤 Speech recognition not available")
            return None
        
        try:
            with self.microphone as source:
                print("🎤 Listening...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            
            text = self.recognizer.recognize_google(audio, language=language or self.current_language)
            print(f"Recognized: {text}")
            return text
        except Exception as e:
            print(f"Speech recognition error: {e}")
            return None
    
    def set_language(self, language_code):
        """Set current language"""
        if language_code in self.supported_languages:
            self.current_language = language_code
            return True
        return False
    
    def get_supported_languages(self):
        """Get list of supported languages"""
        return self.supported_languages