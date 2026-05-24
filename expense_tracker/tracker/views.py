from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
import csv, json
from datetime import date

from .models import expense, category  
from .forms import Expenseform 

from django.core.serializers.json import DjangoJSONEncoder



@login_required
def add_expense(request):
    form = Expenseform(request.POST or None)
    if form.is_valid():
        obj = form.save(commit=False)
        obj.user = request.user
        obj.save()
        return redirect('expense_list')
    return render(request, 'tracker/add_expense.html', {'form': form})


@login_required
def expense_list(request):
    expenses = expense.objects.filter(user=request.user)
    categories = category.objects.filter(user=request.user)


    category_id = request.GET.get('category')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    keyword = request.GET.get('keyword')

    if category_id and category_id != 'all':
        expenses = expenses.filter(category_id=category_id)
    if start_date:
        expenses = expenses.filter(date__gte=start_date)
    if end_date:
        expenses = expenses.filter(date__lte=end_date)
    if keyword:
        expenses = expenses.filter(title__icontains=keyword)

    context = {
        'expenses': expenses,
        'categories': categories,
        'filter_data': {
            'category': category_id,
            'start_date': start_date,
            'end_date': end_date,
            'keyword': keyword,
        }
    }
    return render(request, 'tracker/expense_list.html', context)


@login_required
def edit_expense(request, id):
    exp = get_object_or_404(expense, id=id, user=request.user)
    form = Expenseform(request.POST or None, instance=exp)
    if form.is_valid():
        form.save()
        return redirect('expense_list')
    return render(request, 'tracker/add_expense.html', {'form': form, 'edit': True})

@login_required
def delete_expense(request, id):
    exp = get_object_or_404(expense, id=id, user=request.user)
    exp.delete()
    return redirect('expense_list')


@login_required
def dashboard(request):
    user = request.user

    # Filters (Optional: future use)
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    expenses = expense.objects.filter(user=user)

    if start_date and end_date:
        expenses = expenses.filter(date__range=[start_date, end_date])
    else:
        # Default: Current month
        today = date.today()
        start_of_month = today.replace(day=1)
        expenses = expenses.filter(date__gte=start_of_month)

    total_today = expenses.filter(date=date.today()).aggregate(Sum('amount'))['amount__sum'] or 0
    total_month = expenses.aggregate(Sum('amount'))['amount__sum'] or 0

    
    category_data = expenses.values('category').annotate(total=Sum('amount'))
    chart_labels = [item['category'] for item in category_data]
    chart_data = [item['total'] for item in category_data]

    
    zipped_chart = zip(chart_labels, chart_data)

    
    top_expenses = expenses.order_by('-amount')[:3]

    context = {
        'total_today': total_today,
        'total_month': total_month,
        'top_expenses': top_expenses,
        'zipped_chart': zipped_chart,
        'chart_labels': json.dumps(chart_labels, cls=DjangoJSONEncoder), 
        'chart_data': json.dumps(chart_data, cls=DjangoJSONEncoder),
        'start_date': start_date,
        'end_date': end_date,

    }

    return render(request, 'tracker/dashboard.html', context)

@login_required
def export_expenses_csv(request):
    expenses = expense.objects.filter(user=request.user).order_by('-date')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="expenses.csv"'

    writer = csv.writer(response)
    writer.writerow(['Title', 'Amount', 'Category', 'Date'])

    for exp in expenses:
        writer.writerow([
            exp.title,
            exp.amount,
            exp.category if exp.category else 'Uncategorized',
            exp.date
        ])

    return response
