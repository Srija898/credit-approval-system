from decimal import Decimal, getcontext
getcontext().prec = 28
def round_to_nearest_lakh(amount):
    lakh = Decimal(100000)
    return int((Decimal(amount) / lakh).quantize(Decimal('1')) * lakh)
def calculate_emi(principal, annual_rate_percent, tenure_months):
    from decimal import Decimal
    P = Decimal(principal)
    r = (Decimal(annual_rate_percent) / Decimal(100)) / Decimal(12)
    n = Decimal(tenure_months)
    if n == 0:
        return Decimal('0.00')
    if r == 0:
        return (P / n).quantize(Decimal('0.01'))
    numerator = P * r * (1 + r) ** n
    denominator = (1 + r) ** n - 1
    emi = (numerator / denominator).quantize(Decimal('0.01'))
    return emi