import sqlite3
import json
from datetime import datetime, timedelta
import hashlib
import os
from pathlib import Path
import re

class DatabaseManager:
    def __init__(self, db_path="financial_advisor.db"):
        self.db_path = db_path
        self.init_database()
        self.user_limit = 100
    
    def init_database(self):
        """Initialize database with all required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table with enhanced fields
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_profile_complete BOOLEAN DEFAULT FALSE,
                is_active BOOLEAN DEFAULT TRUE,
                login_attempts INTEGER DEFAULT 0,
                last_attempt TIMESTAMP
            )
        ''')
        
        # User profiles table with enhanced fields
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE,
                full_name TEXT NOT NULL,
                age INTEGER,
                occupation TEXT,
                monthly_income REAL,
                family_size INTEGER,
                location TEXT,
                risk_tolerance TEXT DEFAULT 'moderate',
                investment_experience TEXT DEFAULT 'beginner',
                financial_goals TEXT,
                preferred_language TEXT DEFAULT 'en',
                education_level TEXT,
                marital_status TEXT,
                current_savings REAL DEFAULT 0,
                debt_amount REAL DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Enhanced transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT,
                type TEXT NOT NULL,
                description TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tags TEXT,
                recurring BOOLEAN DEFAULT FALSE,
                payment_method TEXT,
                location TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Market data tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stocks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                current_price REAL,
                change_percent REAL,
                market_cap REAL,
                pe_ratio REAL,
                sector TEXT,
                exchange TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mutual_funds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scheme_code TEXT UNIQUE NOT NULL,
                scheme_name TEXT NOT NULL,
                nav REAL,
                category TEXT,
                fund_house TEXT,
                expense_ratio REAL,
                returns_1y REAL,
                returns_3y REAL,
                returns_5y REAL,
                aum REAL,
                risk_level TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fixed_deposits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bank_name TEXT NOT NULL,
                tenure_months INTEGER NOT NULL,
                interest_rate REAL NOT NULL,
                min_amount REAL,
                senior_citizen_rate REAL,
                compounding_frequency TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS government_schemes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scheme_name TEXT NOT NULL,
                scheme_type TEXT,
                description TEXT,
                eligibility TEXT,
                benefits TEXT,
                how_to_apply TEXT,
                official_website TEXT,
                ministry TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Enhanced portfolio table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS portfolio (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                investment_type TEXT NOT NULL,
                symbol TEXT,
                name TEXT NOT NULL,
                quantity REAL,
                purchase_price REAL,
                current_price REAL,
                purchase_date DATE,
                maturity_date DATE,
                status TEXT DEFAULT 'active',
                investment_goal TEXT,
                auto_invest BOOLEAN DEFAULT FALSE,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Chatbot learning tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_id TEXT,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                intent TEXT,
                confidence REAL,
                feedback_rating INTEGER,
                context_data TEXT,
                language TEXT DEFAULT 'en',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_intents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                intent_name TEXT UNIQUE NOT NULL,
                patterns TEXT NOT NULL,
                responses TEXT NOT NULL,
                context_required TEXT,
                entity_requirements TEXT,
                priority INTEGER DEFAULT 1,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE,
                notification_frequency TEXT DEFAULT 'weekly',
                risk_alerts BOOLEAN DEFAULT TRUE,
                market_updates BOOLEAN DEFAULT TRUE,
                goal_reminders BOOLEAN DEFAULT TRUE,
                preferred_investment_types TEXT,
                budget_categories TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Initialize chatbot intents
        self.initialize_chatbot_intents(cursor)
        
        conn.commit()
        conn.close()
    
    def initialize_chatbot_intents(self, cursor):
        """Initialize chatbot with predefined intents"""
        intents_data = [
            {
                'intent_name': 'greeting',
                'patterns': json.dumps(['hello', 'hi', 'hey', 'good morning', 'good evening', 'namaste', 'how are you']),
                'responses': json.dumps([
                    'Hello! I\'m your AI financial advisor. How can I help you today?',
                    'Hi there! Ready to improve your financial health?',
                    'Namaste! I\'m here to assist with your financial queries.',
                    'Hello! What financial topic would you like to discuss?'
                ]),
                'priority': 10
            },
            {
                'intent_name': 'investment_advice',
                'patterns': json.dumps(['invest', 'investment', 'where to invest', 'best investment', 'portfolio', 'mutual fund', 'stocks', 'shares', 'sip']),
                'responses': json.dumps([
                    'I can help you with investment planning! What\'s your risk tolerance and investment timeline?',
                    'Investment planning is crucial. Let me know your age, income, and goals for personalized advice.',
                    'Great question about investments! Are you looking for short-term or long-term investments?'
                ]),
                'priority': 9
            },
            {
                'intent_name': 'budget_planning',
                'patterns': json.dumps(['budget', 'budgeting', 'expense', 'spending', 'money management', 'save money', 'financial plan']),
                'responses': json.dumps([
                    'I can help you create a personalized budget! The 50-30-20 rule is a good starting point.',
                    'Budgeting is key to financial success. Would you like me to analyze your spending patterns?',
                    'Let\'s create a budget that works for you. What\'s your monthly income?'
                ]),
                'priority': 9
            },
            {
                'intent_name': 'tax_planning',
                'patterns': json.dumps(['tax', 'income tax', 'tax saving', 'deduction', '80c', 'tax slab', 'tax planning']),
                'responses': json.dumps([
                    'Tax planning can save you thousands! Are you looking for tax-saving investments or deductions?',
                    'I can help optimize your taxes. What\'s your current income bracket?',
                    'Let\'s explore tax-saving options. Do you want to know about 80C investments?'
                ]),
                'priority': 8
            },
            {
                'intent_name': 'loan_queries',
                'patterns': json.dumps(['loan', 'personal loan', 'home loan', 'car loan', 'education loan', 'emi', 'interest rate']),
                'responses': json.dumps([
                    'I can help you understand loan options and calculate EMIs. What type of loan are you considering?',
                    'Loan planning requires careful consideration. What\'s the loan amount you\'re thinking about?',
                    'Let me help you find the best loan options based on your profile.'
                ]),
                'priority': 8
            },
            {
                'intent_name': 'market_data',
                'patterns': json.dumps(['stock price', 'market', 'nse', 'bse', 'share price', 'market update', 'stock market']),
                'responses': json.dumps([
                    'I can provide current market data. Which stock or sector are you interested in?',
                    'The market is constantly changing. Let me get you the latest information.',
                    'Which specific stocks or indices would you like to know about?'
                ]),
                'priority': 7
            },
            {
                'intent_name': 'retirement_planning',
                'patterns': json.dumps(['retirement', 'pension', 'retirement fund', 'old age', 'retirement planning', 'ppf']),
                'responses': json.dumps([
                    'Retirement planning is crucial! How old are you and when do you plan to retire?',
                    'Starting early gives you a huge advantage. What\'s your current age and target retirement age?',
                    'Let\'s calculate how much you need for a comfortable retirement.'
                ]),
                'priority': 8
            },
            {
                'intent_name': 'emergency_fund',
                'patterns': json.dumps(['emergency fund', 'emergency', 'contingency', 'backup money', 'rainy day fund']),
                'responses': json.dumps([
                    'Emergency funds are essential! Aim for 6-12 months of expenses. What are your monthly expenses?',
                    'Great thinking about emergency funds! How much do you currently have saved?',
                    'Emergency funds provide peace of mind. Let\'s calculate your ideal emergency fund size.'
                ]),
                'priority': 9
            }
        ]
        
        for intent in intents_data:
            cursor.execute('''
                INSERT OR IGNORE INTO chat_intents 
                (intent_name, patterns, responses, priority)
                VALUES (?, ?, ?, ?)
            ''', (intent['intent_name'], intent['patterns'], intent['responses'], intent['priority']))
    
    def get_user_count(self):
        """Get current number of users"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM users WHERE is_active = TRUE')
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def hash_password(self, password):
        """Hash password for secure storage"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def validate_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def validate_password(self, password):
        """Validate password strength"""
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        if not re.search(r'\d', password):
            return False, "Password must contain at least one number"
        return True, "Password is valid"
    
    def create_user(self, username, email, password, phone=None):
        """Create new user account with validation"""
        # Check user limit
        if self.get_user_count() >= self.user_limit:
            return None, "Maximum user limit reached (100 users)"
        
        # Validate inputs
        if not username or len(username) < 3:
            return None, "Username must be at least 3 characters long"
        
        if not self.validate_email(email):
            return None, "Invalid email format"
        
        is_valid, password_msg = self.validate_password(password)
        if not is_valid:
            return None, password_msg
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, phone)
                VALUES (?, ?, ?, ?)
            ''', (username.lower(), email.lower(), password_hash, phone))
            
            user_id = cursor.lastrowid
            
            # Create default user preferences
            cursor.execute('''
                INSERT INTO user_preferences (user_id)
                VALUES (?)
            ''', (user_id,))
            
            conn.commit()
            return user_id, "Account created successfully"
        except sqlite3.IntegrityError as e:
            if 'username' in str(e):
                return None, "Username already exists"
            elif 'email' in str(e):
                return None, "Email already registered"
            else:
                return None, "Registration failed"
        finally:
            conn.close()
    
    def authenticate_user(self, username, password):
        """Authenticate user login with attempt tracking"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if account is locked
        cursor.execute('''
            SELECT login_attempts, last_attempt FROM users 
            WHERE username = ? OR email = ?
        ''', (username.lower(), username.lower()))
        
        attempt_data = cursor.fetchone()
        if attempt_data:
            attempts, last_attempt = attempt_data
            if attempts >= 5:
                if last_attempt:
                    last_time = datetime.strptime(last_attempt, '%Y-%m-%d %H:%M:%S')
                    if datetime.now() - last_time < timedelta(minutes=15):
                        conn.close()
                        return None, False, "Account temporarily locked. Try again in 15 minutes."
        
        password_hash = self.hash_password(password)
        cursor.execute('''
            SELECT id, is_profile_complete, is_active FROM users 
            WHERE (username = ? OR email = ?) AND password_hash = ?
        ''', (username.lower(), username.lower(), password_hash))
        
        result = cursor.fetchone()
        
        if result:
            user_id, is_profile_complete, is_active = result
            
            if not is_active:
                conn.close()
                return None, False, "Account is deactivated"
            
            # Reset login attempts and update last login
            cursor.execute('''
                UPDATE users 
                SET last_login = CURRENT_TIMESTAMP, login_attempts = 0, last_attempt = NULL
                WHERE id = ?
            ''', (user_id,))
            conn.commit()
            
            conn.close()
            return user_id, not is_profile_complete, "Login successful"
        else:
            # Increment login attempts
            cursor.execute('''
                UPDATE users 
                SET login_attempts = login_attempts + 1, last_attempt = CURRENT_TIMESTAMP
                WHERE username = ? OR email = ?
            ''', (username.lower(), username.lower()))
            conn.commit()
            
            conn.close()
            return None, False, "Invalid username/email or password"
    
    def create_user_profile(self, user_id, profile_data):
        """Create comprehensive user profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO user_profiles 
            (user_id, full_name, age, occupation, monthly_income, family_size, 
             location, risk_tolerance, investment_experience, financial_goals, 
             preferred_language, education_level, marital_status, current_savings, debt_amount)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            profile_data.get('full_name'),
            profile_data.get('age'),
            profile_data.get('occupation'),
            profile_data.get('monthly_income'),
            profile_data.get('family_size'),
            profile_data.get('location'),
            profile_data.get('risk_tolerance', 'moderate'),
            profile_data.get('investment_experience', 'beginner'),
            json.dumps(profile_data.get('financial_goals', [])),
            profile_data.get('preferred_language', 'en'),
            profile_data.get('education_level'),
            profile_data.get('marital_status'),
            profile_data.get('current_savings', 0),
            profile_data.get('debt_amount', 0)
        ))
        
        # Mark profile as complete
        cursor.execute('''
            UPDATE users SET is_profile_complete = TRUE WHERE id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()
    
    def get_user_profile(self, user_id):
        """Get comprehensive user profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT up.*, u.username, u.email, u.phone, u.created_at
            FROM user_profiles up
            JOIN users u ON up.user_id = u.id
            WHERE up.user_id = ?
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'user_id': result[1],
                'full_name': result[2],
                'age': result[3],
                'occupation': result[4],
                'monthly_income': result[5],
                'family_size': result[6],
                'location': result[7],
                'risk_tolerance': result[8],
                'investment_experience': result[9],
                'financial_goals': json.loads(result[10]) if result[10] else [],
                'preferred_language': result[11],
                'education_level': result[12],
                'marital_status': result[13],
                'current_savings': result[14],
                'debt_amount': result[15],
                'username': result[16],
                'email': result[17],
                'phone': result[18],
                'created_at': result[19]
            }
        return None
    
    # Additional methods for market data and chatbot functionality will be added below...
    
    def add_transaction(self, user_id, amount, category, trans_type, description="", subcategory="", tags=None, payment_method="", location=""):
        """Add enhanced transaction"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO transactions 
            (user_id, amount, category, subcategory, type, description, tags, payment_method, location)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, amount, category, subcategory, trans_type, description, 
              json.dumps(tags) if tags else None, payment_method, location))
        
        conn.commit()
        conn.close()
    
    def get_user_transactions(self, user_id, days=30, limit=100, category=None, trans_type=None):
        """Get filtered user transactions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT * FROM transactions 
            WHERE user_id = ? AND date >= datetime('now', '-{} days')
        '''.format(days)
        
        params = [user_id]
        
        if category:
            query += ' AND category = ?'
            params.append(category)
        
        if trans_type:
            query += ' AND type = ?'
            params.append(trans_type)
        
        query += ' ORDER BY date DESC LIMIT ?'
        params.append(limit)
        
        cursor.execute(query, params)
        transactions = cursor.fetchall()
        conn.close()
        return transactions
    
    def save_chat_conversation(self, user_id, session_id, user_message, bot_response, intent=None, confidence=None, context_data=None, language='en'):
        """Save chatbot conversation for learning"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO chat_conversations 
            (user_id, session_id, user_message, bot_response, intent, confidence, context_data, language)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, session_id, user_message, bot_response, intent, confidence, 
              json.dumps(context_data) if context_data else None, language))
        
        conn.commit()
        conn.close()
    
    def get_chat_intents(self):
        """Get all active chat intents"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT intent_name, patterns, responses, priority 
            FROM chat_intents 
            WHERE is_active = TRUE 
            ORDER BY priority DESC
        ''')
        
        intents = []
        for row in cursor.fetchall():
            intents.append({
                'intent': row[0],
                'patterns': json.loads(row[1]),
                'responses': json.loads(row[2]),
                'priority': row[3]
            })
        
        conn.close()
        return intents
    
    def update_chat_feedback(self, conversation_id, rating):
        """Update feedback for chatbot conversation"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE chat_conversations 
            SET feedback_rating = ? 
            WHERE id = ?
        ''', (rating, conversation_id))
        
        conn.commit()
        conn.close()