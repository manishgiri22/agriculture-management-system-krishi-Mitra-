from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from django.utils import timezone
from datetime import timedelta
from .models import Expense
from .forms import ExpenseForm
from crop_management.models import Crop


@login_required
def expense_list(request):
    """List all expenses for the logged-in farmer."""
    expenses = Expense.objects.filter(farmer=request.user).select_related('crop')
    
    # Filtering
    category = request.GET.get('category')
    month = request.GET.get('month')
    
    if category:
        expenses = expenses.filter(category=category)
    if month:
        expenses = expenses.filter(date__month=month)
    
    total = expenses.aggregate(total=Sum('amount'))['total'] or 0
    
    return render(request, 'expense_management/expense_list.html', {
        'expenses': expenses,
        'total': total,
        'selected_category': category,
        'selected_month': month,
    })


@login_required
def expense_create(request):
    """Create a new expense."""
    if not request.user.is_farmer():
        messages.error(request, 'Only farmers can create expenses.')
        return redirect('dashboard:index')
    
    crops = Crop.objects.filter(farm__farmer=request.user)
    
    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.farmer = request.user
            expense.save()
            messages.success(request, 'Expense recorded successfully!')
            return redirect('expense_management:expense_list')
    else:
        form = ExpenseForm()
        form.fields['crop'].queryset = crops
    
    return render(request, 'expense_management/expense_form.html', {'form': form, 'title': 'Add New Expense'})


@login_required
def expense_update(request, pk):
    """Update expense details."""
    expense = get_object_or_404(Expense, pk=pk, farmer=request.user)
    
    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES, instance=expense)
        if form.is_valid():
            form.save()
            messages.success(request, 'Expense updated successfully!')
            return redirect('expense_management:expense_list')
    else:
        form = ExpenseForm(instance=expense)
        form.fields['crop'].queryset = Crop.objects.filter(farm__farmer=request.user)
    
    return render(request, 'expense_management/expense_form.html', {'form': form, 'expense': expense, 'title': 'Update Expense'})


@login_required
def expense_delete(request, pk):
    """Delete an expense."""
    expense = get_object_or_404(Expense, pk=pk, farmer=request.user)
    
    if request.method == 'POST':
        expense.delete()
        messages.success(request, 'Expense deleted successfully!')
        return redirect('expense_management:expense_list')
    return render(request, 'expense_management/expense_confirm_delete.html', {'expense': expense})


@login_required
def expense_summary(request):
    """Expense summary by category and month."""
    expenses = Expense.objects.filter(farmer=request.user)
    
    # Monthly totals
    monthly_totals = expenses.values('date__year', 'date__month').annotate(
        total=Sum('amount')
    ).order_by('-date__year', '-date__month')[:12]
    
    # Category totals
    category_totals = expenses.values('category').annotate(
        total=Sum('amount')
    ).order_by('-total')
    
    # Current month total
    current_month = timezone.now().month
    current_year = timezone.now().year
    current_month_total = expenses.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    return render(request, 'expense_management/expense_summary.html', {
        'monthly_totals': monthly_totals,
        'category_totals': category_totals,
        'current_month_total': current_month_total,
    })

