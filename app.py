from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
import sys
from pathlib import Path

# Add parent directory to path
parent_dir = Path(__file__).parent.parent
sys.path.append(str(parent_dir))

from database.db_manager import DatabaseManager
from models.ml_recommender import MLRecommender
from models.chatbot import IntelligentChatbot
from utils.language_manager import LanguageManager
from utils.financial_calculator import FinancialCalculator

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Initialize components
db_manager = DatabaseManager()
ml_recommender = MLRecommender()
language_manager = LanguageManager()
calculator = FinancialCalculator()

@app.route('/')
def index():
    """Home page"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user_id, is_new_user = db_manager.authenticate_user(username, password)
        
        if user_id:
            session['user_id'] = user_id
            if is_new_user:
                return redirect(url_for('profile_setup'))
            else:
                return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registration page"""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        user_id = db_manager.create_user(username, email, password)
        
        if user_id:
            session['user_id'] = user_id
            return redirect(url_for('profile_setup'))
        else:
            return render_template('register.html', error='Username or email already exists')
    
    return render_template('register.html')

@app.route('/profile-setup', methods=['GET', 'POST'])
def profile_setup():
    """Profile setup page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        profile_data = {
            'full_name': request.form['full_name'],
            'age': int(request.form['age']),
            'occupation': request.form['occupation'],
            'monthly_income': float(request.form['monthly_income']),
            'family_size': int(request.form['family_size']),
            'location': request.form['location'],
            'risk_tolerance': request.form['risk_tolerance'],
            'investment_experience': request.form['investment_experience'],
            'financial_goals': [],
            'preferred_language': request.form.get('preferred_language', 'en')
        }
        
        db_manager.create_user_profile(session['user_id'], profile_data)
        return redirect(url_for('dashboard'))
    
    return render_template('profile_setup.html')

@app.route('/dashboard')
def dashboard():
    """Main dashboard"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_profile = db_manager.get_user_profile(session['user_id'])
    transactions = db_manager.get_user_transactions(session['user_id'], days=30)
    portfolio = db_manager.get_portfolio(session['user_id'])
    
    # Calculate metrics
    monthly_income = sum(t[2] for t in transactions if t[5] == 'income')
    monthly_expenses = sum(t[2] for t in transactions if t[5] == 'expense')
    portfolio_value = sum((p[6] or 0) * (p[7] or 0) for p in portfolio)
    
    # Get AI recommendations
    budget_rec = ml_recommender.recommend_budget(user_profile) if user_profile else {}
    investment_rec = ml_recommender.recommend_investment(user_profile) if user_profile else {}
    
    return render_template('dashboard.html', 
                         user_profile=user_profile,
                         monthly_income=monthly_income,
                         monthly_expenses=monthly_expenses,
                         portfolio_value=portfolio_value,
                         budget_recommendations=budget_rec,
                         investment_recommendations=investment_rec)

@app.route('/portfolio')
def portfolio():
    """Portfolio page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    portfolio_data = db_manager.get_portfolio(session['user_id'])
    return render_template('portfolio.html', portfolio=portfolio_data)

@app.route('/transactions')
def transactions():
    """Transactions page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    transactions_data = db_manager.get_user_transactions(session['user_id'], days=90)
    return render_template('transactions.html', transactions=transactions_data)

@app.route('/api/chat', methods=['POST'])
def chat_api():
    """Chat API endpoint"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    message = data.get('message', '')
    language = data.get('language', 'en')
    
    chatbot = IntelligentChatbot(db_manager, language_manager)
    response = chatbot.get_response(message, session['user_id'], language)
    
    return jsonify({'response': response})

@app.route('/api/calculate', methods=['POST'])
def calculate_api():
    """Financial calculation API"""
    data = request.get_json()
    calc_type = data.get('type')
    
    if calc_type == 'sip':
        monthly = float(data.get('monthly', 0))
        rate = float(data.get('rate', 0))
        years = float(data.get('years', 0))
        
        result = calculator.calculate_sip_maturity(monthly, rate, years)
        return jsonify({'result': result})
    
    elif calc_type == 'emi':
        principal = float(data.get('principal', 0))
        rate = float(data.get('rate', 0))
        years = float(data.get('years', 0))
        
        result = calculator.calculate_emi(principal, rate, years)
        return jsonify({'result': result})
    
    return jsonify({'error': 'Invalid calculation type'}), 400

@app.route('/logout')
def logout():
    """Logout"""
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)