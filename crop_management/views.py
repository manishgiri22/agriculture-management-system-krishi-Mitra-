from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from .models import Crop
from .forms import CropForm
from farm_management.models import Farm


@login_required
def crop_list(request):
    """List all crops for the logged-in farmer."""
    crops = Crop.objects.filter(farm__farmer=request.user).select_related('farm')
    return render(request, 'crop_management/crop_list.html', {'crops': crops})


@login_required
def crop_create(request):
    """Create a new crop."""
    if not request.user.is_farmer():
        messages.error(request, 'Only farmers can create crops.')
        return redirect('dashboard:index')
    
    farms = Farm.objects.filter(farmer=request.user)
    
    if not farms.exists():
        messages.warning(request, 'Please create a farm first before adding crops.')
        return redirect('farm_management:farm_create')
    
    if request.method == 'POST':
        form = CropForm(request.POST)
        if form.is_valid():
            crop = form.save()
            messages.success(request, 'Crop created successfully!')
            return redirect('crop_management:crop_list')
        else:
            form.fields['farm'].queryset = farms
    else:
        form = CropForm()
        form.fields['farm'].queryset = farms
    
    return render(request, 'crop_management/crop_form.html', {'form': form, 'title': 'Add New Crop'})


@login_required
def crop_detail(request, pk):
    """View crop details."""
    crop = get_object_or_404(Crop, pk=pk, farm__farmer=request.user)
    expenses = crop.expenses.all()
    sales = crop.sales.all()
    
    context = {
        'crop': crop,
        'expenses': expenses,
        'sales': sales,
        'total_expenses': crop.get_total_expenses(),
        'total_sales': crop.get_total_sales(),
        'profit': crop.get_profit(),
    }
    return render(request, 'crop_management/crop_detail.html', context)


@login_required
def crop_update(request, pk):
    """Update crop details."""
    crop = get_object_or_404(Crop, pk=pk, farm__farmer=request.user)
    
    if request.method == 'POST':
        form = CropForm(request.POST, instance=crop)
        if form.is_valid():
            form.save()
            messages.success(request, 'Crop updated successfully!')
            return redirect('crop_management:crop_detail', pk=crop.pk)
    else:
        form = CropForm(instance=crop)
        form.fields['farm'].queryset = Farm.objects.filter(farmer=request.user)
    
    return render(request, 'crop_management/crop_form.html', {'form': form, 'crop': crop, 'title': 'Update Crop'})


@login_required
def crop_delete(request, pk):
    """Delete a crop."""
    crop = get_object_or_404(Crop, pk=pk, farm__farmer=request.user)
    
    if request.method == 'POST':
        crop.delete()
        messages.success(request, 'Crop deleted successfully!')
        return redirect('crop_management:crop_list')
    return render(request, 'crop_management/crop_confirm_delete.html', {'crop': crop})

