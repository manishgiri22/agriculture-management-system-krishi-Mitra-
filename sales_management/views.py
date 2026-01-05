from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from django.utils import timezone
from .models import Sale
from .forms import SaleForm
from crop_management.models import Crop


@login_required
def sale_list(request):
    """List all sales for the logged-in farmer."""
    sales = Sale.objects.filter(farmer=request.user).select_related('crop')
    
    # Filtering
    payment_status = request.GET.get('payment_status')
    month = request.GET.get('month')
    
    if payment_status:
        sales = sales.filter(payment_status=payment_status)
    if month:
        sales = sales.filter(sale_date__month=month)
    
    total = sales.aggregate(total=Sum('amount'))['total'] or 0
    paid_total = sales.aggregate(total=Sum('paid_amount'))['total'] or 0
    pending_total = total - paid_total
    
    return render(request, 'sales_management/sale_list.html', {
        'sales': sales,
        'total': total,
        'paid_total': paid_total,
        'pending_total': pending_total,
        'selected_status': payment_status,
        'selected_month': month,
    })


@login_required
def sale_create(request):
    """Create a new sale."""
    if not request.user.is_farmer():
        messages.error(request, 'Only farmers can create sales.')
        return redirect('dashboard:index')
    
    crops = Crop.objects.filter(farm__farmer=request.user)
    
    if request.method == 'POST':
        form = SaleForm(request.POST)
        if form.is_valid():
            sale = form.save(commit=False)
            sale.farmer = request.user
            sale.save()
            messages.success(request, 'Sale recorded successfully!')
            return redirect('sales_management:sale_list')
    else:
        form = SaleForm()
        form.fields['crop'].queryset = crops
    
    return render(request, 'sales_management/sale_form.html', {'form': form, 'title': 'Add New Sale'})


@login_required
def sale_update(request, pk):
    """Update sale details."""
    sale = get_object_or_404(Sale, pk=pk, farmer=request.user)
    
    if request.method == 'POST':
        form = SaleForm(request.POST, instance=sale)
        if form.is_valid():
            form.save()
            messages.success(request, 'Sale updated successfully!')
            return redirect('sales_management:sale_list')
    else:
        form = SaleForm(instance=sale)
        form.fields['crop'].queryset = Crop.objects.filter(farm__farmer=request.user)
    
    return render(request, 'sales_management/sale_form.html', {'form': form, 'sale': sale, 'title': 'Update Sale'})


@login_required
def sale_delete(request, pk):
    """Delete a sale."""
    sale = get_object_or_404(Sale, pk=pk, farmer=request.user)
    
    if request.method == 'POST':
        sale.delete()
        messages.success(request, 'Sale deleted successfully!')
        return redirect('sales_management:sale_list')
    return render(request, 'sales_management/sale_confirm_delete.html', {'sale': sale})


@login_required
def sale_summary(request):
    """Sales summary by month and payment status."""
    sales = Sale.objects.filter(farmer=request.user)
    
    # Monthly totals
    monthly_totals = sales.values('sale_date__year', 'sale_date__month').annotate(
        total=Sum('amount')
    ).order_by('-sale_date__year', '-sale_date__month')[:12]
    
    # Payment status totals
    status_totals = sales.values('payment_status').annotate(
        total=Sum('amount')
    ).order_by('-total')
    
    # Current month total
    current_month = timezone.now().month
    current_year = timezone.now().year
    current_month_total = sales.filter(
        sale_date__year=current_year,
        sale_date__month=current_month
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    return render(request, 'sales_management/sale_summary.html', {
        'monthly_totals': monthly_totals,
        'status_totals': status_totals,
        'current_month_total': current_month_total,
    })

