from decimal import Decimal
from datetime import date
from .utils import calculate_emi

def check_loan_eligibility(customer, requested_amount, interest_rate, tenure_months, loans_queryset, credit_compute_fn):
    score, meta = credit_compute_fn(customer, loans_queryset)
    today = date.today()
    total_current_emi = Decimal('0')
    for loan in loans_queryset.filter(approved=True):
        if loan.end_date is None or loan.end_date >= today:
            total_current_emi += Decimal(loan.monthly_installment or 0)
    fifty_percent_salary = Decimal(customer.monthly_income) * Decimal('0.5')
    if total_current_emi > fifty_percent_salary:
        return {
            'customer_id': customer.customer_id,
            'approval': False,
            'interest_rate': float(interest_rate),
            'corrected_interest_rate': None,
            'tenure': tenure_months,
            'monthly_installment': None,
            'reason': 'Existing EMIs exceed 50% of monthly income',
            'credit_score': score,
            'meta': meta
        }
    corrected_interest = None
    approved = False
    if score > 50:
        approved = True
    elif 30 < score <= 50:
        min_rate = Decimal('12.0')
        if Decimal(interest_rate) > min_rate:
            approved = True
        else:
            corrected_interest = float(min_rate)
            approved = False
    elif 10 < score <= 30:
        min_rate = Decimal('16.0')
        if Decimal(interest_rate) > min_rate:
            approved = True
        else:
            corrected_interest = float(min_rate)
            approved = False
    else:
        approved = False
    used_rate = Decimal(interest_rate) if (approved or corrected_interest is None) else Decimal(corrected_interest)
    emi = calculate_emi(Decimal(requested_amount), used_rate, tenure_months)
    return {
        'customer_id': customer.customer_id,
        'approval': approved,
        'interest_rate': float(interest_rate),
        'corrected_interest_rate': corrected_interest if corrected_interest else float(used_rate),
        'tenure': tenure_months,
        'monthly_installment': float(emi),
        'credit_score': score,
        'meta': meta
    }