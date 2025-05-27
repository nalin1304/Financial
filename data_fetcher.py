import requests
import json
from datetime import datetime, timedelta
import threading
import time

class DataFetcher:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.last_update = None
        self.update_interval = 3600  # 1 hour
        
    def update_market_data(self):
        """Update market data when internet is available"""
        try:
            # Check internet connectivity
            response = requests.get('https://httpbin.org/status/200', timeout=5)
            if response.status_code == 200:
                self.fetch_stock_data()
                self.fetch_mutual_fund_data()
                self.fetch_fd_rates()
                self.fetch_government_schemes()
                self.last_update = datetime.now()
        except requests.RequestException:
            print("No internet connection - using cached data")
    
    def fetch_stock_data(self):
        """Fetch stock market data"""
        # Sample stock data (in real implementation, use actual API)
        sample_stocks = [
            {'symbol': 'RELIANCE', 'name': 'Reliance Industries', 'price': 2450.50, 'change': 1.2},
            {'symbol': 'TCS', 'name': 'Tata Consultancy Services', 'price': 3680.75, 'change': -0.8},
            {'symbol': 'INFY', 'name': 'Infosys Limited', 'price': 1456.30, 'change': 2.1},
            {'symbol': 'HDFC', 'name': 'HDFC Bank', 'price': 1678.90, 'change': 0.5},
            {'symbol': 'ICICIBANK', 'name': 'ICICI Bank', 'price': 945.60, 'change': -1.3}
        ]
        
        for stock in sample_stocks:
            self.db_manager.update_market_data(stock['symbol'], 'stock', stock)
    
    def fetch_mutual_fund_data(self):
        """Fetch mutual fund data"""
        sample_mfs = [
            {
                'symbol': 'SBI_BLUECHIP',
                'name': 'SBI Blue Chip Fund',
                'nav': 45.67,
                'category': 'Large Cap',
                'returns_1y': 12.5,
                'returns_3y': 15.2,
                'expense_ratio': 0.65
            },
            {
                'symbol': 'HDFC_TOP100',
                'name': 'HDFC Top 100 Fund',
                'nav': 678.34,
                'category': 'Large Cap',
                'returns_1y': 14.8,
                'returns_3y': 16.7,
                'expense_ratio': 0.75
            },
            {
                'symbol': 'AXIS_MIDCAP',
                'name': 'Axis Midcap Fund',
                'nav': 56.78,
                'category': 'Mid Cap',
                'returns_1y': 18.5,
                'returns_3y': 22.1,
                'expense_ratio': 0.95
            }
        ]
        
        for mf in sample_mfs:
            self.db_manager.update_market_data(mf['symbol'], 'mutual_fund', mf)
    
    def fetch_fd_rates(self):
        """Fetch FD rates from major banks"""
        sample_fd_rates = [
            {
                'bank': 'SBI',
                'rates': {
                    '1_year': 6.8,
                    '2_year': 7.0,
                    '3_year': 7.1,
                    '5_year': 7.2
                }
            },
            {
                'bank': 'HDFC',
                'rates': {
                    '1_year': 7.0,
                    '2_year': 7.2,
                    '3_year': 7.3,
                    '5_year': 7.4
                }
            },
            {
                'bank': 'ICICI',
                'rates': {
                    '1_year': 6.9,
                    '2_year': 7.1,
                    '3_year': 7.2,
                    '5_year': 7.3
                }
            }
        ]
        
        for bank_data in sample_fd_rates:
            self.db_manager.update_market_data(bank_data['bank'], 'fd_rates', bank_data)
    
    def fetch_government_schemes(self):
        """Fetch latest government schemes"""
        schemes_data = [
            {
                'scheme_name': 'Pradhan Mantri Jan Dhan Yojana',
                'scheme_type': 'Banking',
                'description': 'Financial inclusion program ensuring access to financial services',
                'eligibility_criteria': 'All Indian citizens above 10 years',
                'benefits': json.dumps([
                    'Zero balance account',
                    'RuPay debit card',
                    'Accident insurance cover of ₹2 lakh',
                    'Life insurance cover of ₹30,000'
                ]),
                'application_process': 'Visit nearest bank branch with identity proof'
            },
            {
                'scheme_name': 'Atal Pension Yojana',
                'scheme_type': 'Pension',
                'description': 'Pension scheme for unorganized sector workers',
                'eligibility_criteria': 'Age 18-40 years, savings bank account holder',
                'benefits': json.dumps([
                    'Guaranteed pension between ₹1,000 to ₹5,000',
                    'Government co-contribution for eligible subscribers',
                    'Tax benefits under Section 80CCD'
                ]),
                'application_process': 'Apply through bank or online portal'
            },
            {
                'scheme_name': 'Sukanya Samriddhi Yojana',
                'scheme_type': 'Savings',
                'description': 'Savings scheme for girl child education and marriage',
                'eligibility_criteria': 'Girl child below 10 years of age',
                'benefits': json.dumps([
                    'High interest rate (currently 7.6%)',
                    'Tax benefits under Section 80C',
                    'Tax-free maturity proceeds',
                    '21-year maturity period'
                ]),
                'application_process': 'Open account at post office or authorized bank'
            }
        ]
        
        # Update schemes in database
        for scheme in schemes_data:
            # You would implement update_scheme method in db_manager
            pass
    
    def get_cached_data(self, symbol, data_type):
        """Get cached market data"""
        return self.db_manager.get_market_data(symbol, data_type)
    
    def is_data_fresh(self, last_updated, max_age_hours=1):
        """Check if data is fresh enough"""
        if not last_updated:
            return False
        
        try:
            update_time = datetime.strptime(last_updated, '%Y-%m-%d %H:%M:%S')
            age = datetime.now() - update_time
            return age.total_seconds() < (max_age_hours * 3600)
        except:
            return False