from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Customer, Loan
from .serializers import CustomerRegisterSerializer, EligibilityRequestSerializer
from .utils import round_to_nearest_lakh, calculate_emi
from .eligibility import check_loan_eligibility
from .credit import compute_credit_score
from decimal import Decimal
from datetime import date

class RegisterView(APIView):
    def post(self, request):
        ser = CustomerRegisterSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        monthly_income = data['monthly_income']
        approved_limit = round_to_nearest_lakh(Decimal(monthly_income) * Decimal(36))
        customer = Customer.objects.create(
            first_name=data['first_name'],
            last_name=data['last_name'],
            age=data['age'],
            monthly_income=monthly_income,
            phone_number=data['phone_number'],
            approved_limit=approved_limit
        )
        out = {
            'customer_id': customer.customer_id,
            'name': f"{customer.first_name} {customer.last_name}",
            'age': customer.age,
            'monthly_income': float(customer.monthly_income),
            'approved_limit': customer.approved_limit,
            'phone_number': customer.phone_number
        }
        return Response(out, status=status.HTTP_201_CREATED)

class CheckEligibilityView(APIView):
    def post(self, request):
        ser = EligibilityRequestSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        try:
            customer = Customer.objects.get(customer_id=data['customer_id'])
        except Customer.DoesNotExist:
            return Response({'detail':'customer not found'}, status=status.HTTP_404_NOT_FOUND)
        loans_qs = Loan.objects.filter(customer=customer)
        res = check_loan_eligibility(customer, data['loan_amount'], data['interest_rate'], data['tenure'], loans_qs, compute_credit_score)
        return Response(res, status=status.HTTP_200_OK)

class CreateLoanView(APIView):
    def post(self, request):
        ser = EligibilityRequestSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        try:
            customer = Customer.objects.get(customer_id=data['customer_id'])
        except Customer.DoesNotExist:
            return Response({'detail':'customer not found'}, status=status.HTTP_404_NOT_FOUND)
        loans_qs = Loan.objects.filter(customer=customer)
        eligibility = check_loan_eligibility(customer, data['loan_amount'], data['interest_rate'], data['tenure'], loans_qs, compute_credit_score)
        if not eligibility['approval']:
            return Response({
                'loan_id': None,
                'customer_id': customer.customer_id,
                'loan_approved': False,
                'message': eligibility.get('reason') or 'Loan not approved as per credit rules',
                'monthly_installment': eligibility.get('monthly_installment')
            }, status=status.HTTP_200_OK)
        used_interest = Decimal(data['interest_rate'])
        emi = calculate_emi(Decimal(data['loan_amount']), used_interest, data['tenure'])
        loan = Loan.objects.create(
            customer=customer,
            loan_amount=data['loan_amount'],
            tenure_months=data['tenure'],
            interest_rate=used_interest,
            monthly_installment=emi,
            approved=True,
            start_date=date.today(),
            end_date=None
        )
        customer.current_debt = Decimal(customer.current_debt) + Decimal(data['loan_amount'])
        customer.save()
        return Response({
            'loan_id': loan.loan_id,
            'customer_id': customer.customer_id,
            'loan_approved': True,
            'message': 'Loan approved',
            'monthly_installment': float(emi)
        }, status=status.HTTP_201_CREATED)

class ViewLoanView(APIView):
    def get(self, request, loan_id):
        try:
            loan = Loan.objects.select_related('customer').get(loan_id=loan_id)
        except Loan.DoesNotExist:
            return Response({'detail':'loan not found'}, status=status.HTTP_404_NOT_FOUND)
        customer = loan.customer
        out = {
            'loan_id': loan.loan_id,
            'customer': {
                'id': customer.customer_id,
                'first_name': customer.first_name,
                'last_name': customer.last_name,
                'phone_number': customer.phone_number,
                'age': customer.age
            },
            'loan_amount': float(loan.loan_amount),
            'interest_rate': float(loan.interest_rate),
            'loan_approved': loan.approved,
            'monthly_installment': float(loan.monthly_installment),
            'tenure': loan.tenure_months,
        }
        return Response(out, status=status.HTTP_200_OK)

class ViewLoansByCustomer(APIView):
    def get(self, request, customer_id):
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return Response({'detail':'customer not found'}, status=status.HTTP_404_NOT_FOUND)
        loans = Loan.objects.filter(customer=customer, approved=True)
        out_list = []
        for loan in loans:
            repayments_left = loan.tenure_months - getattr(loan, 'emis_paid_on_time', 0)
            out_list.append({
                'loan_id': loan.loan_id,
                'loan_amount': float(loan.loan_amount),
                'loan_approved': loan.approved,
                'interest_rate': float(loan.interest_rate),
                'monthly_installment': float(loan.monthly_installment),
                'repayments_left': max(0, repayments_left)
            })
        return Response(out_list, status=status.HTTP_200_OK)