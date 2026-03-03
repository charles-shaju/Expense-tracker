from django.shortcuts import render

def index(request):
    return render(request, 'userpreferences/index.html')
from django.shortcuts import render
import os
import json
from django.conf import settings
from .models import UserPreference
from django.contrib import messages

def index(request):
    currency_data = []
    file_path = os.path.join(settings.BASE_DIR, 'currencies.json')

    # 1. Open and read the JSON file
    with open(file_path, 'r') as json_file:
        data = json.load(json_file)
        for k, v in enumerate(data):
            currency_data.append({'name': v['name'], 'value': v['name']})

    # 2. Check if user already has a preference
    exists = UserPreference.objects.filter(user=request.user).exists()
    user_preferences = None
    if exists:
        user_preferences = UserPreference.objects.get(user=request.user)

    # 3. Handle Form Submission (POST)
    if request.method == 'GET':
        return render(request, 'userpreferences/index.html', {'currencies': data, 'user_preferences': user_preferences})

    else: # POST request
        currency = request.POST['currency']
        monthly_limit = request.POST['monthly_limit']  # <--- Get the value

        if exists:
            user_preferences.currency = currency
            user_preferences.monthly_limit = monthly_limit # <--- Save it
            user_preferences.save()
        else:
            UserPreference.objects.create(user=request.user, currency=currency, monthly_limit=monthly_limit)
            
        messages.success(request, 'Preferences saved')
        return render(request, 'userpreferences/index.html', {'currencies': data, 'user_preferences': user_preferences})