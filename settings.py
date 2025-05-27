import json
import os
from pathlib import Path

class Settings:
    def __init__(self):
        self.config_file = Path(__file__).parent / 'config.json'
        self.load_settings()
    
    def load_settings(self):
        """Load settings from config file"""
        default_settings = {
            "database": {
                "path": "financial_advisor.db",
                "backup_interval": 24
            },
            "voice": {
                "language": "en",
                "rate": 150,
                "volume": 0.8,
                "enabled": True
            },
            "ui": {
                "theme": "clam",
                "font_size": 12,
                "fullscreen": False
            },
            "features": {
                "voice_enabled": True,
                "offline_mode": True,
                "multi_language": True
            }
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    self.settings = json.load(f)
            except:
                self.settings = default_settings
        else:
            self.settings = default_settings
            self.save_settings()
    
    def save_settings(self):
        """Save settings to config file"""
        try:
            os.makedirs(self.config_file.parent, exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(self.settings, f, indent=4)
        except Exception as e:
            print(f"Failed to save settings: {e}")
    
    def get(self, key, default=None):
        """Get setting value"""
        keys = key.split('.')
        value = self.settings
        for k in keys:
            value = value.get(k, default)
            if value is None:
                return default
        return value