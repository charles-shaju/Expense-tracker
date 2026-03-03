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
    



@login_required(login_url='/auth/login')
def index(request):
    expenses = Expense.objects.filter(owner=request.user)
    context = {
        'expenses': expenses
    }
    return render(request, 'expenses/index.html', context)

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
def expense_category_summary(request):
    todays_date = datetime.date.today()
    six_months_ago = todays_date - datetime.timedelta(days=30*6)
    expenses = Expense.objects.filter(owner=request.user, 
                                      date__gte=six_months_ago, date__lte=todays_date)
    
    finalrep = {}

    def get_category(expense):
        return expense.category
    
    # Organize data: { "Food": 500, "Travel": 200 }
    category_list = list(set(map(get_category, expenses)))

    for x in expenses:
        for y in category_list:
            finalrep[y] = get_category_amount(y)

    return JsonResponse({'expense_category_data': finalrep}, safe=False)

def get_category_amount(category):
    amount = 0
    filtered_by_category = Expense.objects.filter(category=category)
    for item in filtered_by_category:
        amount += item.amount
    return amount