from celery import shared_task
import pandas as pd
from decimal import Decimal
from .models import Customer, Loan
from .utils import round_to_nearest_lakh, calculate_emi
import datetime

@shared_task
def ingest_customers_and_loans(customer_excel_path, loan_excel_path):
    cust_df = pd.read_excel(customer_excel_path)
    loan_df = pd.read_excel(loan_excel_path)
    for _, row in cust_df.iterrows():
        monthly_salary = Decimal(row['monthly_salary'])
        approved_limit = round_to_nearest_lakh(monthly_salary * Decimal(36))
        Customer.objects.update_or_create(
            phone_number=str(row['phone_number']),
            defaults={
                'first_name': str(row['first_name']),
                'last_name': str(row['last_name']),
                'monthly_income': monthly_salary,
                'approved_limit': approved_limit,
                'current_debt': Decimal(row.get('current_debt', 0))
            }
        )
    for _, row in loan_df.iterrows():
        try:
            cust = Customer.objects.get(customer_id=int(row['customer id']))
        except Exception:
            continue
        start_date = None
        end_date = None
        if not pd.isna(row.get('start date')):
            start_date = pd.to_datetime(row.get('start date')).date()
        if not pd.isna(row.get('end date')):
            end_date = pd.to_datetime(row.get('end date')).date()
        loan_amt = Decimal(row['loan amount'])
        tenure = int(row['tenure'])
        interest = Decimal(row['interest rate'])
        emi = calculate_emi(loan_amt, interest, tenure)
        Loan.objects.update_or_create(
            loan_id=int(row['loan id']),
            defaults={
                'customer': cust,
                'loan_amount': loan_amt,
                'tenure_months': tenure,
                'interest_rate': interest,
                'monthly_installment': emi,
                'emis_paid_on_time': int(row.get('EMIs paid on time', 0)),
                'start_date': start_date,
                'end_date': end_date,
                'approved': True
            }
        )
    return {'status':'done'}