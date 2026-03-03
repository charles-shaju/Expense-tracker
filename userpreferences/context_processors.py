from .models import UserPreference

def currency(request):
    currency_data = {}
    if request.user.is_authenticated:
        try:
            preferences = UserPreference.objects.get(user=request.user)
            currency_data['currency'] = preferences.currency
        except UserPreference.DoesNotExist:
            currency_data['currency'] = 'USD' # Default
            
    return currency_data