from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import RegisterForm, CheckoutForm
from .models import Product, Order, OrderItem

def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("home")
        messages.error(request, "The username or password is incorrect.")
    return render(request, "store/login.html")

def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account is ready. Welcome to ShopEasy!")
        return redirect("home")
    return render(request, "store/register.html", {"form": form})

def logout_view(request):
    logout(request)
    return redirect("login")

@login_required
def home(request):
    featured = Product.objects.filter(is_featured=True)[:4]
    if not featured:
        featured = Product.objects.all()[:4]
    return render(request, "store/home.html", {"featured": featured})

@login_required
def products(request):
    qs = Product.objects.all()
    audience = request.GET.get("audience", "")
    category = request.GET.get("category", "")
    max_price = request.GET.get("max_price", "")
    search = request.GET.get("q", "").strip()
    if audience in dict(Product.AUDIENCE_CHOICES):
        qs = qs.filter(audience=audience)
    if category in dict(Product.CATEGORY_CHOICES):
        qs = qs.filter(category=category)
    if max_price:
        try:
            qs = qs.filter(price__lte=Decimal(max_price))
        except Exception:
            max_price = ""
    if search:
        qs = qs.filter(name__icontains=search)
    return render(request, "store/products.html", {
        "products": qs, "audiences": Product.AUDIENCE_CHOICES,
        "categories": Product.CATEGORY_CHOICES, "selected_audience": audience,
        "selected_category": category, "max_price": max_price, "search": search,
    })

@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "store/product_detail.html", {"product": product})

@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if product.stock < 1:
        messages.error(request, "This product is currently out of stock.")
    else:
        cart = request.session.get("cart", {})
        key = str(pk)
        cart[key] = min(int(cart.get(key, 0)) + 1, product.stock)
        request.session["cart"] = cart
        messages.success(request, "Added to your bag.")
    return redirect(request.META.get("HTTP_REFERER", "products"))

@login_required
def cart(request):
    cart_data = request.session.get("cart", {})
    items, total = [], Decimal("0.00")
    for key, quantity in cart_data.items():
        product = Product.objects.filter(pk=key).first()
        if product:
            line_total = product.price * int(quantity)
            items.append({"product": product, "quantity": int(quantity), "line_total": line_total})
            total += line_total
    return render(request, "store/cart.html", {"items": items, "total": total})

@login_required
@require_POST
def update_cart(request, pk):
    cart_data = request.session.get("cart", {})
    product = get_object_or_404(Product, pk=pk)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        quantity = 1
    if quantity <= 0:
        cart_data.pop(str(pk), None)
    else:
        cart_data[str(pk)] = min(quantity, product.stock)
    request.session["cart"] = cart_data
    return redirect("cart")

@login_required
@require_POST
def remove_from_cart(request, pk):
    cart_data = request.session.get("cart", {})
    cart_data.pop(str(pk), None)
    request.session["cart"] = cart_data
    return redirect("cart")

@login_required
def checkout(request):
    cart_data = request.session.get("cart", {})
    if not cart_data:
        messages.info(request, "Your bag is empty.")
        return redirect("products")
    products_in_cart = []
    total = Decimal("0.00")
    for key, quantity in cart_data.items():
        product = Product.objects.filter(pk=key).first()
        if product:
            quantity = int(quantity)
            products_in_cart.append((product, quantity))
            total += product.price * quantity
    form = CheckoutForm(request.POST or None, initial={"full_name": request.user.get_full_name()})
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            for product, quantity in products_in_cart:
                if product.stock < quantity:
                    messages.error(request, f"Not enough stock for {product.name}.")
                    return redirect("cart")
            data = form.cleaned_data
            order = Order.objects.create(user=request.user, total=total, **data)
            for product, quantity in products_in_cart:
                OrderItem.objects.create(order=order, product=product, quantity=quantity, unit_price=product.price)
                product.stock -= quantity
                product.save(update_fields=["stock"])
        request.session["cart"] = {}
        return render(request, "store/order_success.html", {"order": order})
    return render(request, "store/checkout.html", {"form": form, "total": total})

@login_required
def orders(request):
    return render(request, "store/orders.html", {"orders": request.user.orders.prefetch_related("items__product").all()})
