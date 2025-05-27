import math
from datetime import datetime, timedelta, date
import numpy as np

class FinancialCalculator:
    @staticmethod
    def calculate_emi(principal, annual_rate, tenure_years):
        """Calculate EMI for a loan"""
        monthly_rate = annual_rate / (12 * 100)
        tenure_months = tenure_years * 12
        
        if monthly_rate == 0:
            return principal / tenure_months
        
        emi = principal * monthly_rate * (1 + monthly_rate)**tenure_months / ((1 + monthly_rate)**tenure_months - 1)
        return round(emi, 2)
    
    @staticmethod
    def calculate_sip_maturity(monthly_investment, annual_rate, years):
        """Calculate SIP maturity amount"""
        months = years * 12
        monthly_rate = annual_rate / (12 * 100)
        
        if monthly_rate == 0:
            return monthly_investment * months
        
        maturity = monthly_investment * (((1 + monthly_rate)**months - 1) / monthly_rate) * (1 + monthly_rate)
        return round(maturity, 2)
    
    @staticmethod
    def calculate_compound_interest(principal, annual_rate, years, compound_frequency=1):
        """Calculate compound interest"""
        amount = principal * (1 + annual_rate/(100 * compound_frequency))**(compound_frequency * years)
        return round(amount, 2)
    
    @staticmethod
    def calculate_retirement_corpus(current_age, retirement_age, monthly_expense, inflation_rate=6):
        """Calculate required retirement corpus"""
        years_to_retirement = retirement_age - current_age
        future_monthly_expense = monthly_expense * (1 + inflation_rate/100)**years_to_retirement
        annual_expense = future_monthly_expense * 12
        
        # Assuming 25 years post retirement and 4% withdrawal rate
        corpus_required = annual_expense / 0.04
        return round(corpus_required, 2)
    
    @staticmethod
    def calculate_goal_sip(target_amount, years, expected_return):
        """Calculate monthly SIP required for a goal"""
        months = years * 12
        monthly_rate = expected_return / (12 * 100)
        
        if monthly_rate == 0:
            return target_amount / months
        
        monthly_sip = target_amount * monthly_rate / (((1 + monthly_rate)**months - 1) * (1 + monthly_rate))
        return round(monthly_sip, 2)
    
    @staticmethod
    def calculate_tax_liability(income, regime='new'):
        """Calculate income tax liability"""
        if regime == 'new':
            # New tax regime slabs (FY 2023-24)
            slabs = [
                (300000, 0),
                (300000, 5),
                (300000, 10),
                (300000, 15),
                (300000, 20),
                (float('inf'), 30)
            ]
            rebate_limit = 700000
            rebate_amount = 25000
        else:
            # Old tax regime slabs
            slabs = [
                (250000, 0),
                (250000, 5),
                (500000, 20),
                (float('inf'), 30)
            ]
            rebate_limit = 500000
            rebate_amount = 12500
        
        tax = 0
        remaining_income = income
        
        for slab_limit, rate in slabs:
            if remaining_income <= 0:
                break
            
            taxable_in_slab = min(remaining_income, slab_limit)
            tax += taxable_in_slab * rate / 100
            remaining_income -= taxable_in_slab
        
        # Apply rebate if eligible
        if income <= rebate_limit:
            tax = max(0, tax - rebate_amount)
        
        # Add cess (4%)
        tax_with_cess = tax * 1.04
        
        return round(tax_with_cess, 2)
    
    @staticmethod
    def calculate_insurance_need(annual_income, age, dependents, existing_insurance=0, debt=0):
        """Calculate life insurance requirement using income replacement method"""
        # Income replacement multiplier based on age
        if age < 30:
            multiplier = 15
        elif age < 40:
            multiplier = 12
        elif age < 50:
            multiplier = 10
        else:
            multiplier = 8
        
        # Adjust for dependents
        dependent_factor = 1 + (dependents * 0.2)
        
        # Calculate insurance need
        insurance_need = (annual_income * multiplier * dependent_factor) + debt - existing_insurance
        
        return max(0, round(insurance_need, 2))
    
    @staticmethod
    def calculate_emergency_fund(monthly_expenses, months=6):
        """Calculate emergency fund requirement"""
        return monthly_expenses * months
    
    @staticmethod
    def calculate_loan_affordability(monthly_income, existing_emis=0, foir=0.5):
        """Calculate maximum affordable loan EMI"""
        # FOIR - Fixed Obligation to Income Ratio
        max_emi = (monthly_income * foir) - existing_emis
        return max(0, round(max_emi, 2))
    
    @staticmethod
    def calculate_home_loan_eligibility(monthly_income, age, interest_rate, existing_emis=0):
        """Calculate home loan eligibility"""
        # Maximum tenure based on age
        max_tenure = min(30, 65 - age)
        
        # Calculate affordable EMI
        affordable_emi = FinancialCalculator.calculate_loan_affordability(monthly_income, existing_emis)
        
        # Calculate loan amount from EMI
        monthly_rate = interest_rate / (12 * 100)
        tenure_months = max_tenure * 12
        
        if monthly_rate == 0:
            loan_amount = affordable_emi * tenure_months
        else:
            loan_amount = affordable_emi * ((1 + monthly_rate)**tenure_months - 1) / (monthly_rate * (1 + monthly_rate)**tenure_months)
        
        return {
            'eligible_amount': round(loan_amount, 2),
            'max_tenure_years': max_tenure,
            'monthly_emi': affordable_emi
        }
    
    @staticmethod
    def calculate_fd_maturity(principal, annual_rate, years, compound_frequency=4):
        """Calculate FD maturity amount"""
        return FinancialCalculator.calculate_compound_interest(principal, annual_rate, years, compound_frequency)
    
    @staticmethod
    def calculate_ppf_maturity(annual_contribution, years=15, interest_rate=7.1):
        """Calculate PPF maturity amount"""
        total_maturity = 0
        
        for year in range(years):
            # Each year's contribution compounds for remaining years
            remaining_years = years - year
            year_maturity = FinancialCalculator.calculate_compound_interest(
                annual_contribution, interest_rate, remaining_years
            )
            total_maturity += year_maturity
        
        return round(total_maturity, 2)
    
    @staticmethod
    def calculate_inflation_impact(current_amount, inflation_rate, years):
        """Calculate future value considering inflation"""
        future_value = current_amount * (1 + inflation_rate/100)**years
        return round(future_value, 2)
    
    @staticmethod
    def calculate_real_return(nominal_return, inflation_rate):
        """Calculate real return after inflation"""
        real_return = ((1 + nominal_return/100) / (1 + inflation_rate/100) - 1) * 100
        return round(real_return, 2)
    
    @staticmethod
    def calculate_portfolio_returns(investments):
        """Calculate portfolio weighted returns
        investments: list of dicts with 'amount' and 'return' keys
        """
        total_investment = sum(inv['amount'] for inv in investments)
        
        if total_investment == 0:
            return 0
        
        weighted_return = sum(
            (inv['amount'] / total_investment) * inv['return'] 
            for inv in investments
        )
        
        return round(weighted_return, 2)
    
    @staticmethod
    def calculate_asset_allocation(age, risk_tolerance='moderate'):
        """Calculate recommended asset allocation"""
        # Base equity allocation based on age
        base_equity = max(20, 100 - age)
        
        # Adjust based on risk tolerance
        risk_adjustments = {
            'very_low': -20,
            'low': -10,
            'moderate': 0,
            'high': 10,
            'very_high': 20
        }
        
        equity_percent = max(10, min(80, base_equity + risk_adjustments.get(risk_tolerance, 0)))
        debt_percent = max(15, 70 - equity_percent)
        gold_percent = 10
        cash_percent = max(5, 100 - equity_percent - debt_percent - gold_percent)
        
        return {
            'equity': equity_percent,
            'debt': debt_percent,
            'gold': gold_percent,
            'cash': cash_percent
        }
    
    @staticmethod
    def calculate_sip_vs_lumpsum(amount, annual_return, years):
        """Compare SIP vs Lumpsum investment"""
        # Lumpsum calculation
        lumpsum_maturity = FinancialCalculator.calculate_compound_interest(amount, annual_return, years)
        
        # SIP calculation (assuming monthly SIP of amount/12)
        monthly_sip = amount / 12
        sip_maturity = FinancialCalculator.calculate_sip_maturity(monthly_sip, annual_return, years)
        
        return {
            'lumpsum_maturity': lumpsum_maturity,
            'sip_maturity': sip_maturity,
            'difference': round(abs(lumpsum_maturity - sip_maturity), 2),
            'better_option': 'Lumpsum' if lumpsum_maturity > sip_maturity else 'SIP'
        }   