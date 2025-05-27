import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
from pathlib import Path
import traceback
import sqlite3

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def safe_import():
    """Safely import modules with error handling"""
    try:
        from ui.login_page import LoginPage
        from ui.register_page import RegisterPage
        from ui.profile_setup import ProfileSetup
        from ui.main_dashboard import MainDashboard
        from database.db_manager import DatabaseManager
        from utils.language_manager import LanguageManager
        from config.settings import Settings
        from data.sample_data_generator import SampleDataGenerator
        from models.simple_chatbot import SimpleChatbot
        
        return LoginPage, RegisterPage, ProfileSetup, MainDashboard, DatabaseManager, LanguageManager, Settings, SampleDataGenerator, SimpleChatbot
    except ImportError as e:
        print(f"Import error: {e}")
        messagebox.showerror("Setup Error", 
                           f"Missing required files. Please ensure all files are in correct directories.\nError: {e}")
        return None

class AdvancedFinancialAdvisor:
    def __init__(self):
        # Import modules
        imports = safe_import()
        if not imports:
            sys.exit(1)
        
        self.LoginPage, self.RegisterPage, self.ProfileSetup, self.MainDashboard, self.DatabaseManager, self.LanguageManager, self.Settings, self.SampleDataGenerator, self.SimpleChatbot = imports
        
        self.root = tk.Tk()
        self.root.title("Rural Financial Advisor - ग्रामीण वित्तीय सलाहकार")
        self.root.geometry("1400x900")
        
        # Theme management
        self.dark_mode = False
        self.apply_theme()
        
        # Initialize core components with error handling
        try:
            print("🔧 Initializing components...")
            self.settings = self.Settings()
            print("✅ Settings loaded")
            
            self.db_manager = self.DatabaseManager()
            print("✅ Database initialized")
            
            self.language_manager = self.LanguageManager()
            print("✅ Language manager initialized")
            
            # Initialize chatbot
            self.chatbot = self.SimpleChatbot(self.db_manager, self.language_manager)
            print("✅ Chatbot initialized")
            
            # Generate sample data if needed
            self.init_sample_data()
            
        except Exception as e:
            messagebox.showerror("Initialization Error", f"Failed to initialize components: {str(e)}")
            print(f"Initialization error: {e}")
            traceback.print_exc()
            self.root.destroy()
            return
        
        # Set default language
        self.current_language = 'hi'  # Default to Hindi for rural users
        self.current_user = None
        
        # Apply modern styling
        self.setup_styling()
        
        # Start with login page
        self.show_login()
        
        print("🚀 Application started successfully!")
    
    def apply_theme(self):
        """Apply light or dark theme"""
        if self.dark_mode:
            self.bg_color = '#1a1a1a'
            self.fg_color = '#ffffff'
            self.card_bg = '#2d2d2d'
            self.accent_color = '#4CAF50'
            self.error_color = '#f44336'
            self.success_color = '#4CAF50'
        else:
            self.bg_color = '#f5f5f5'
            self.fg_color = '#212121'
            self.card_bg = '#ffffff'
            self.accent_color = '#2196F3'
            self.error_color = '#d32f2f'
            self.success_color = '#388E3C'
        
        self.root.configure(bg=self.bg_color)
    
    def toggle_theme(self):
        """Toggle between light and dark mode"""
        self.dark_mode = not self.dark_mode
        self.apply_theme()
        # Refresh current view
        if hasattr(self, 'current_view'):
            self.current_view()
    
    def init_sample_data(self):
        """Initialize sample data if database is empty"""
        try:
            # Check if we have data
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            # Check stocks table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='stocks'")
            if not cursor.fetchone():
                print("📊 Creating tables and generating sample data...")
                conn.close()
                # Re-initialize database to create tables
                self.db_manager.init_database()
                
                # Generate sample data
                data_generator = self.SampleDataGenerator(self.db_manager)
                data_generator.generate_all_sample_data()
            else:
                cursor.execute('SELECT COUNT(*) FROM stocks')
                stock_count = cursor.fetchone()[0]
                conn.close()
                
                if stock_count == 0:
                    print("📊 Generating sample data...")
                    data_generator = self.SampleDataGenerator(self.db_manager)
                    data_generator.generate_all_sample_data()
                    
        except Exception as e:
            print(f"Sample data generation error: {e}")
            traceback.print_exc()
    
    def setup_styling(self):
        """Setup modern UI styling"""
        try:
            style = ttk.Style()
            style.theme_use('clam')
            
            # Configure styles based on theme
            style.configure('Title.TLabel', 
                           font=('Segoe UI', 24, 'bold'),
                           foreground=self.fg_color,
                           background=self.bg_color)
            
            style.configure('Heading.TLabel',
                           font=('Segoe UI', 16, 'bold'),
                           foreground=self.fg_color,
                           background=self.bg_color)
            
            style.configure('Modern.TButton',
                           font=('Segoe UI', 10),
                           padding=(20, 10))
            
        except Exception as e:
            print(f"Styling error: {e}")
    
    def show_login(self):
        """Show login page"""
        self.clear_window()
        self.current_view = self.show_login
        try:
            self.login_page = self.LoginPage(
                self.root, 
                self.db_manager, 
                self.language_manager,
                self.on_login_success,
                self.show_register,
                self
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load login page: {str(e)}")
            traceback.print_exc()
    
    def show_register(self):
        """Show registration page"""
        self.clear_window()
        self.current_view = self.show_register
        try:
            self.register_page = self.RegisterPage(
                self.root,
                self.db_manager,
                self.language_manager,
                self.on_register_success,
                self.show_login,
                self
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load registration page: {str(e)}")
            traceback.print_exc()
    
    def show_profile_setup(self, user_id):
        """Show profile setup for new users"""
        self.clear_window()
        self.current_view = lambda: self.show_profile_setup(user_id)
        try:
            self.profile_setup = self.ProfileSetup(
                self.root,
                self.db_manager,
                self.language_manager,
                user_id,
                self.on_profile_complete,
                self
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load profile setup: {str(e)}")
            traceback.print_exc()
    
    def show_dashboard(self, user_id):
        """Show main dashboard"""
        self.clear_window()
        self.current_view = lambda: self.show_dashboard(user_id)
        try:
            self.dashboard = self.MainDashboard(
                self.root,
                self.db_manager,
                self.language_manager,
                self.chatbot,
                user_id,
                self.on_logout,
                self
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load dashboard: {str(e)}")
            traceback.print_exc()
    
    def on_login_success(self, user_id, is_new_user):
        """Handle successful login"""
        self.current_user = user_id
        if is_new_user:
            self.show_profile_setup(user_id)
        else:
            self.show_dashboard(user_id)
    
    def on_register_success(self, user_id, is_new_user):
        """Handle successful registration"""
        self.current_user = user_id
        self.show_profile_setup(user_id)
    
    def on_profile_complete(self, user_id):
        """Handle profile setup completion"""
        self.show_dashboard(user_id)
    
    def on_logout(self):
        """Handle user logout"""
        self.current_user = None
        self.show_login()
    
    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def run(self):
        """Start the application"""
        try:
            self.root.mainloop()
        except Exception as e:
            print(f"Application error: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    try:
        print("🚀 Starting Rural Financial Advisor...")
        app = AdvancedFinancialAdvisor()
        app.run()
    except Exception as e:
        print(f"Failed to start application: {e}")
        traceback.print_exc()
        input("Press Enter to exit...")