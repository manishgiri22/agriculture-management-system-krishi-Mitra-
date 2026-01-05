from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, Min, Max
from django.db import transaction
from django.http import JsonResponse
from .models import Product, Category, Cart, Order, OrderItem
from .forms import ProductForm, CheckoutForm


@login_required
def product_list(request):
    """List all published products with advanced filtering and sorting."""
    # Get ALL active and available products for buyers
    # Products must be: is_active=True, status='published', and quantity > 0
    products = Product.objects.filter(
        is_active=True,
        status='published', 
        quantity__gt=0
    ).select_related('farmer', 'category', 'crop')
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )
    
    # Category filter
    category_slug = request.GET.get('category', '')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    # Price range filter
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            pass
    
    # Availability filter
    availability = request.GET.get('availability', '')
    if availability == 'in_stock':
        products = products.filter(quantity__gt=0)
    elif availability == 'low_stock':
        products = products.filter(quantity__lte=10, quantity__gt=0)
    
    # Sorting
    sort_by = request.GET.get('sort', 'featured')
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'latest':
        products = products.order_by('-created_at')
    elif sort_by == 'name':
        products = products.order_by('name')
    else:  # featured (default)
        products = products.order_by('-is_featured', '-created_at')
    
    # Get all categories for filter
    categories = Category.objects.all().order_by('name')
    
    # Get selected category object if category_slug is provided
    selected_category_obj = None
    if category_slug:
        try:
            selected_category_obj = Category.objects.get(slug=category_slug)
        except Category.DoesNotExist:
            pass
    
    # Calculate price range for filter
    price_range = products.aggregate(
        min_price=Min('price'),
        max_price=Max('price')
    )
    
    total_count = products.count()
    
    return render(request, 'ecommerce/product_list.html', {
        'products': products,
        'categories': categories,
        'selected_category': category_slug,
        'selected_category_obj': selected_category_obj,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
        'selected_availability': availability,
        'sort_by': sort_by,
        'total_count': total_count,
        'price_range': price_range,
    })


@login_required
def product_detail(request, slug):
    """View product details."""
    product = get_object_or_404(Product, slug=slug, is_active=True, status='published')
    return render(request, 'ecommerce/product_detail.html', {'product': product})


@login_required
def farmer_products(request):
    """List products for logged-in farmer."""
    if not request.user.is_farmer():
        messages.error(request, 'Only farmers can manage products.')
        return redirect('dashboard:index')
    
    products = Product.objects.filter(farmer=request.user).select_related('crop', 'category').order_by('-created_at')
    
    # Calculate statistics
    total_products = products.count()
    published_count = products.filter(status='published').count()
    draft_count = products.filter(status='draft').count()
    featured_count = products.filter(is_featured=True).count()
    
    return render(request, 'ecommerce/farmer_products.html', {
        'products': products,
        'total_products': total_products,
        'published_count': published_count,
        'draft_count': draft_count,
        'featured_count': featured_count,
    })


@login_required
def product_create(request):
    """Create a new product."""
    if not request.user.is_farmer():
        messages.error(request, 'Only farmers can create products.')
        return redirect('dashboard:index')
    
    from crop_management.models import Crop
    from .models import Category
    
    # Get crops for the logged-in farmer
    crops = Crop.objects.filter(farm__farmer=request.user)
    categories = Category.objects.all()
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        form.fields['crop'].queryset = crops
        form.fields['category'].queryset = categories
        
        if form.is_valid():
            product = form.save(commit=False)
            product.farmer = request.user
            # Auto-publish products created by farmers so they appear in buyer shop
            if not product.status or product.status == 'draft':
                product.status = 'published'
            # Ensure product is active (visible in buyer shop)
            product.is_active = True
            # Slug will be auto-generated in the model's save method
            product.save()
            messages.success(request, f'Product "{product.name}" created and published successfully! It is now visible in the buyer shop.')
            return redirect('ecommerce:farmer_products')
    else:
        form = ProductForm()
        form.fields['crop'].queryset = crops
        form.fields['category'].queryset = categories
    
    # Show warning if no crops or categories exist
    warnings = []
    if not crops.exists():
        warnings.append('Please create a crop first before adding products.')
    if not categories.exists():
        warnings.append('Please create product categories in the admin panel first.')
    
    return render(request, 'ecommerce/product_form.html', {
        'form': form, 
        'title': 'Add New Product',
        'warnings': warnings,
        'has_crops': crops.exists(),
        'has_categories': categories.exists(),
    })


@login_required
def product_update(request, pk):
    """Update product details."""
    product = get_object_or_404(Product, pk=pk, farmer=request.user)
    
    from crop_management.models import Crop
    from .models import Category
    
    crops = Crop.objects.filter(farm__farmer=request.user)
    categories = Category.objects.all()
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        form.fields['crop'].queryset = crops
        form.fields['category'].queryset = categories
        
        if form.is_valid():
            product = form.save()
            # If product was updated to published, notify the farmer
            if product.status == 'published':
                messages.success(request, f'Product "{product.name}" updated and published! It is now visible in the buyer shop.')
            else:
                messages.success(request, 'Product updated successfully!')
            return redirect('ecommerce:farmer_products')
    else:
        form = ProductForm(instance=product)
        form.fields['crop'].queryset = crops
        form.fields['category'].queryset = categories
    
    return render(request, 'ecommerce/product_form.html', {
        'form': form, 
        'product': product, 
        'title': 'Update Product',
        'has_crops': crops.exists(),
        'has_categories': categories.exists(),
    })


@login_required
def add_to_cart(request, pk):
    """Add product to cart."""
    if not request.user.is_buyer():
        messages.error(request, 'Only buyers can add products to cart.')
        return redirect('ecommerce:product_list')
    
    product = get_object_or_404(Product, pk=pk, is_active=True, status='published')
    quantity = float(request.POST.get('quantity', 1))
    
    # Validate product availability
    if not product.is_available():
        messages.error(request, 'This product is no longer available.')
        return redirect('ecommerce:product_list')
    
    if quantity > product.quantity:
        messages.error(request, f'Insufficient quantity available. Only {product.quantity} {product.unit} in stock.')
        return redirect('ecommerce:product_detail', slug=product.slug)
    
    if quantity <= 0:
        messages.error(request, 'Quantity must be greater than 0.')
        return redirect('ecommerce:product_detail', slug=product.slug)
    
    cart_item, created = Cart.objects.get_or_create(
        buyer=request.user,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        new_quantity = cart_item.quantity + quantity
        if new_quantity > product.quantity:
            messages.error(request, f'Cannot add more. Only {product.quantity} {product.unit} available. You already have {cart_item.quantity} in cart.')
            return redirect('ecommerce:cart')
        cart_item.quantity = new_quantity
        cart_item.save()
    
    messages.success(request, 'Product added to cart!')
    return redirect('ecommerce:cart')


@login_required
def cart(request):
    """View shopping cart."""
    if not request.user.is_buyer():
        messages.error(request, 'Only buyers can view cart.')
        return redirect('dashboard:index')
    
    cart_items = Cart.objects.filter(buyer=request.user).select_related('product')
    total = sum(item.get_total_price() for item in cart_items)
    
    return render(request, 'ecommerce/cart.html', {
        'cart_items': cart_items,
        'total': total,
    })


@login_required
def update_cart(request, pk):
    """Update cart item quantity."""
    cart_item = get_object_or_404(Cart, pk=pk, buyer=request.user)
    quantity = float(request.POST.get('quantity', 1))
    
    # Check if product is still available
    if not cart_item.product.is_available():
        cart_item.delete()
        messages.error(request, f'{cart_item.product.name} is no longer available and has been removed from your cart.')
        return redirect('ecommerce:cart')
    
    if quantity > cart_item.product.quantity:
        messages.error(request, f'Insufficient quantity available. Only {cart_item.product.quantity} {cart_item.product.unit} in stock.')
    elif quantity <= 0:
        cart_item.delete()
        messages.success(request, 'Item removed from cart.')
    else:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, 'Cart updated!')
    
    return redirect('ecommerce:cart')


@login_required
def remove_from_cart(request, pk):
    """Remove item from cart."""
    cart_item = get_object_or_404(Cart, pk=pk, buyer=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('ecommerce:cart')


@login_required
def checkout(request):
    """Checkout process."""
    if not request.user.is_buyer():
        messages.error(request, 'Only buyers can checkout.')
        return redirect('dashboard:index')
    
    cart_items = Cart.objects.filter(buyer=request.user).select_related('product')
    
    if not cart_items.exists():
        messages.error(request, 'Your cart is empty.')
        return redirect('ecommerce:cart')
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Validate stock availability before creating order
            errors = []
            for item in cart_items:
                if item.quantity > item.product.quantity:
                    errors.append(f"Insufficient stock for {item.product.name}. Available: {item.product.quantity} {item.product.unit}")
                if not item.product.is_available():
                    errors.append(f"{item.product.name} is no longer available.")
            
            if errors:
                for error in errors:
                    messages.error(request, error)
                return redirect('ecommerce:cart')
            
            # Use atomic transaction to ensure data consistency
            try:
                with transaction.atomic():
                    # Get farmer from first cart item (assuming all items from same farmer)
                    farmer = cart_items.first().product.farmer
                    
                    # Calculate total amount
                    total_amount = sum(item.get_total_price() for item in cart_items)
                    
                    # Create order
                    order = Order.objects.create(
                        buyer=request.user,
                        farmer=farmer,
                        total_amount=total_amount,
                        shipping_address=form.cleaned_data['shipping_address'],
                        phone=form.cleaned_data['phone'],
                        notes=form.cleaned_data.get('notes', ''),
                        status='pending',  # Order starts as pending
                    )
                    
                    # Create order items and update stock atomically
                    for item in cart_items:
                        # Lock product row for update to prevent race conditions
                        product = Product.objects.select_for_update().get(pk=item.product.pk)
                        
                        # Double-check stock availability
                        if item.quantity > product.quantity:
                            raise ValueError(f"Insufficient stock for {product.name}")
                        
                        # Create order item with price at time of purchase
                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            quantity=item.quantity,
                            price=product.price,
                        )
                        
                        # Update product stock immediately
                        product.quantity -= item.quantity
                        if product.quantity <= 0:
                            product.status = 'out_of_stock'
                        product.save()
                    
                    # Clear cart only after successful order creation
                    cart_items.delete()
                    
                    messages.success(request, f'Order placed successfully! Order Number: {order.order_number}. The farmer will be notified.')
                    return redirect('ecommerce:order_detail', pk=order.pk)
                    
            except ValueError as e:
                messages.error(request, str(e))
                return redirect('ecommerce:cart')
            except Exception as e:
                messages.error(request, 'An error occurred while placing your order. Please try again.')
                return redirect('ecommerce:cart')
    else:
        form = CheckoutForm(initial={
            'shipping_address': request.user.address,
            'phone': request.user.phone,
        })
    
    total = sum(item.get_total_price() for item in cart_items)
    
    return render(request, 'ecommerce/checkout.html', {
        'form': form,
        'cart_items': cart_items,
        'total': total,
    })


@login_required
def order_list(request):
    """List orders for farmers or buyers."""
    if request.user.is_farmer():
        orders = Order.objects.filter(farmer=request.user).select_related('buyer').prefetch_related('items__product')
        # Calculate statistics
        total_orders = orders.count()
        pending_orders = orders.filter(status='pending').count()
        confirmed_orders = orders.filter(status='confirmed').count()
        processing_orders = orders.filter(status='processing').count()
        delivered_orders = orders.filter(status='delivered').count()
        total_revenue = orders.filter(status__in=['confirmed', 'processing', 'shipped', 'delivered']).aggregate(
            total=Sum('total_amount')
        )['total'] or 0
    else:
        orders = Order.objects.filter(buyer=request.user).select_related('farmer').prefetch_related('items__product')
        total_orders = orders.count()
        pending_orders = confirmed_orders = processing_orders = delivered_orders = 0
        total_revenue = 0
    
    return render(request, 'ecommerce/order_list.html', {
        'orders': orders,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'confirmed_orders': confirmed_orders,
        'processing_orders': processing_orders,
        'delivered_orders': delivered_orders,
        'total_revenue': total_revenue,
    })


@login_required
def order_detail(request, pk):
    """View order details."""
    if request.user.is_farmer():
        order = get_object_or_404(Order, pk=pk, farmer=request.user)
    else:
        order = get_object_or_404(Order, pk=pk, buyer=request.user)
    
    return render(request, 'ecommerce/order_detail.html', {'order': order})


@login_required
def farmer_update_order_status(request, pk):
    """Farmer updates order status (accept, process, ship, deliver, cancel)."""
    if not request.user.is_farmer():
        messages.error(request, 'Only farmers can update order status.')
        return redirect('dashboard:index')
    
    order = get_object_or_404(Order, pk=pk, farmer=request.user)
    new_status = request.POST.get('status')
    
    # Define valid status transitions
    valid_transitions = {
        'pending': ['confirmed', 'cancelled'],
        'confirmed': ['processing', 'cancelled'],
        'processing': ['shipped', 'cancelled'],
        'shipped': ['delivered'],
        'delivered': [],  # Final state
        'cancelled': [],  # Final state
    }
    
    if new_status not in valid_transitions.get(order.status, []):
        messages.error(request, f'Invalid status transition from {order.get_status_display()} to {new_status}.')
        return redirect('ecommerce:order_detail', pk=order.pk)
    
    old_status = order.status
    order.status = new_status
    
    # If order is cancelled, restore stock
    if new_status == 'cancelled' and old_status != 'cancelled':
        with transaction.atomic():
            for item in order.items.all():
                product = Product.objects.select_for_update().get(pk=item.product.pk)
                product.quantity += item.quantity
                if product.quantity > 0 and product.status == 'out_of_stock' and product.is_active:
                    product.status = 'published'
                product.save()
    
    order.save()
    
    status_messages = {
        'confirmed': 'Order confirmed! Buyer has been notified.',
        'processing': 'Order is now being processed.',
        'shipped': 'Order has been shipped!',
        'delivered': 'Order marked as delivered!',
        'cancelled': 'Order cancelled. Stock has been restored.',
    }
    
    messages.success(request, status_messages.get(new_status, 'Order status updated.'))
    return redirect('ecommerce:order_detail', pk=order.pk)

