from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Category, Expense
from django.contrib import messages

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Category, Expense




@login_required(login_url='/authentication/login')
def add_expense(request):
    categories = Category.objects.all()
    context = {
        'categories': categories,
        'values': request.POST
    }

    if request.method == 'GET':
        return render(request, 'expenses/add_expense.html', context)

    if request.method == 'POST':
        amount = request.POST['amount']
        description = request.POST['description']
        date = request.POST['expense_date']
        category = request.POST['category']

        if not amount:
            messages.error(request, 'Amount is required')
            return render(request, 'expenses/add_expense.html', context)
        
        if not description:
            messages.error(request, 'Description is required')
            return render(request, 'expenses/add_expense.html', context)

        Expense.objects.create(owner=request.user, amount=amount, date=date, 
                               category=category, description=description)
        messages.success(request, 'Expense saved successfully')

        return redirect('expenses')
    




# ... keep existing imports ...

@login_required(login_url='/auth/login')
def edit_expense(request, id):
    expense = Expense.objects.get(pk=id)
    categories = Category.objects.all()
    
    # Context contains the specific expense we want to edit
    context = {
        'expense': expense,
        'values': expense,
        'categories': categories
    }

    if request.method == 'GET':
        return render(request, 'expenses/edit_expense.html', context)

    if request.method == 'POST':
        amount = request.POST['amount']
        description = request.POST['description']
        date = request.POST['expense_date']
        category = request.POST['category']

        if not amount or not description:
            messages.error(request, 'Amount and Description are required')
            return render(request, 'expenses/edit_expense.html', context)

        # Update the existing object instead of creating a new one
        expense.owner = request.user
        expense.amount = amount
        expense.date = date
        expense.category = category
        expense.description = description
        expense.save() # Saves the changes

        messages.success(request, 'Expense updated successfully')
        return redirect('expenses')

@login_required(login_url='/auth/login')
def delete_expense(request, id):
    expense = Expense.objects.get(pk=id)
    expense.delete()
    messages.success(request, 'Expense removed')
    return redirect('expenses')

from django.http import JsonResponse
import datetime
from django.db.models import Sum

def expense_category_summary(request):
    expenses = Expense.objects.filter(owner=request.user)
    finalrep = {}

    for expense in expenses:
        if expense.category in finalrep:
            finalrep[expense.category] += expense.amount
        else:
            finalrep[expense.category] = expense.amount

    return JsonResponse({'expense_category_data': finalrep}, safe=False)

def get_category_amount(category):
    amount = 0
    filtered_by_category = Expense.objects.filter(category=category)
    for item in filtered_by_category:
        amount += item.amount
    return amount

@login_required(login_url='/auth/login')
def stats_view(request):
    return render(request, 'expenses/stats.html')

import csv
from django.http import HttpResponse

# ... existing imports ...

@login_required(login_url='/auth/login')
def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=Expenses_' + str(datetime.date.today()) + '.csv'
    
    writer = csv.writer(response)
    writer.writerow(['Amount', 'Category', 'Description', 'Date']) # The Header Row

    expenses = Expense.objects.filter(owner=request.user)

    for expense in expenses:
        writer.writerow([expense.amount, expense.category, expense.description, expense.date])

    return response
from django.core.paginator import Paginator

from django.db.models import Sum
import datetime
from userpreferences.models import UserPreference # Import this

@login_required(login_url='/auth/login')
def index(request):
    categories = Category.objects.all()
    expenses = Expense.objects.filter(owner=request.user)
    paginator = Paginator(expenses, 5)
    page_number = request.GET.get('page')
    page_obj = Paginator.get_page(paginator, page_number)
    
    # --- NEW BUDGET LOGIC ---
    total_expenses = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    budget_alert = False
    monthly_limit = 0

    try:
        preferences = UserPreference.objects.get(user=request.user)
        monthly_limit = preferences.monthly_limit
        if monthly_limit and total_expenses > monthly_limit:
            budget_alert = True
    except UserPreference.DoesNotExist:
        pass # User hasn't set preferences yet
    # ------------------------

    context = {
        'expenses': page_obj,
        'budget_alert': budget_alert,     # Pass this to template
        'monthly_limit': monthly_limit,   # Pass this too
        'total_expenses': total_expenses  # Pass total so they see why
    }
    return render(request, 'expenses/index.html', context)
import json
from django.http import JsonResponse

# ... existing imports ...
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def search_expenses(request):
    if request.method == 'POST':
        search_str = json.loads(request.body).get('searchText')
        
        # Search in Amount, Date, Description, or Category
        expenses = Expense.objects.filter(
            amount__istartswith=search_str, owner=request.user) | \
            Expense.objects.filter(
            date__istartswith=search_str, owner=request.user) | \
            Expense.objects.filter(
            description__icontains=search_str, owner=request.user) | \
            Expense.objects.filter(
            category__icontains=search_str, owner=request.user)
        
        data = expenses.values()
        return JsonResponse(list(data), safe=False)