from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from .models import Farm
from .forms import FarmForm


@login_required
def farm_list(request):
    """List all farms for the logged-in farmer."""
    farms = Farm.objects.filter(farmer=request.user).annotate(
        total_crops=Count('crops')
    )
    return render(request, 'farm_management/farm_list.html', {'farms': farms})


@login_required
def farm_create(request):
    """Create a new farm."""
    if not request.user.is_farmer():
        messages.error(request, 'Only farmers can create farms.')
        return redirect('dashboard:index')
    
    if request.method == 'POST':
        form = FarmForm(request.POST)
        if form.is_valid():
            farm = form.save(commit=False)
            farm.farmer = request.user
            farm.save()
            messages.success(request, 'Farm created successfully!')
            return redirect('farm_management:farm_list')
    else:
        form = FarmForm()
    return render(request, 'farm_management/farm_form.html', {'form': form, 'title': 'Add New Farm'})


@login_required
def farm_detail(request, pk):
    """View farm details."""
    farm = get_object_or_404(Farm, pk=pk, farmer=request.user)
    crops = farm.crops.all()
    return render(request, 'farm_management/farm_detail.html', {'farm': farm, 'crops': crops})


@login_required
def farm_update(request, pk):
    """Update farm details."""
    farm = get_object_or_404(Farm, pk=pk, farmer=request.user)
    
    if request.method == 'POST':
        form = FarmForm(request.POST, instance=farm)
        if form.is_valid():
            form.save()
            messages.success(request, 'Farm updated successfully!')
            return redirect('farm_management:farm_detail', pk=farm.pk)
    else:
        form = FarmForm(instance=farm)
    return render(request, 'farm_management/farm_form.html', {'form': form, 'farm': farm, 'title': 'Update Farm'})


@login_required
def farm_delete(request, pk):
    """Delete a farm."""
    farm = get_object_or_404(Farm, pk=pk, farmer=request.user)
    
    if request.method == 'POST':
        farm.delete()
        messages.success(request, 'Farm deleted successfully!')
        return redirect('farm_management:farm_list')
    return render(request, 'farm_management/farm_confirm_delete.html', {'farm': farm})

