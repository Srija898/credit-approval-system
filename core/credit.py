from datetime import date
def compute_credit_score(customer, loans_queryset):
    today = date.today()
    total_emis = 0
    on_time_emis = 0
    for loan in loans_queryset:
        on_time_emis += getattr(loan, 'emis_paid_on_time', 0)
        total_emis += getattr(loan, 'tenure_months', 0)
    past_on_time_ratio = (on_time_emis / total_emis) if total_emis > 0 else 1.0
    n_loans = loans_queryset.count()
    if n_loans == 0:
        num_loans_score = 1.0
    elif n_loans <= 3:
        num_loans_score = 0.9
    elif n_loans <= 6:
        num_loans_score = 0.6
    else:
        num_loans_score = 0.3
    current_year = today.year
    loans_this_year = loans_queryset.filter(start_date__year=current_year).count()
    if loans_this_year == 0:
        activity_score = 1.0
    elif loans_this_year <= 1:
        activity_score = 0.85
    elif loans_this_year == 2:
        activity_score = 0.7
    else:
        activity_score = 0.4
    total_approved_volume = sum([loan.loan_amount for loan in loans_queryset if loan.approved])
    alimit = customer.approved_limit if customer.approved_limit else 1
    ratio = float(total_approved_volume) / float(alimit) if alimit else 0
    if ratio < 0.2:
        volume_score = 1.0
    elif ratio < 0.5:
        volume_score = 0.8
    elif ratio < 0.8:
        volume_score = 0.5
    else:
        volume_score = 0.2
    weights = {'on_time':0.40,'num_loans':0.15,'activity':0.20,'volume':0.25}
    combined = (past_on_time_ratio * weights['on_time'] +
                num_loans_score * weights['num_loans'] +
                activity_score * weights['activity'] +
                volume_score * weights['volume'])
    score = int(round(combined * 100))
    sum_current_loans = sum([loan.loan_amount for loan in loans_queryset if loan.approved and (not loan.end_date or loan.end_date >= today)])
    if float(sum_current_loans) > float(customer.approved_limit):
        score = 0
    return score, {
        'past_on_time_ratio': past_on_time_ratio,
        'n_loans': n_loans,
        'loans_this_year': loans_this_year,
        'approved_volume_ratio': ratio,
    }