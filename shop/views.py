from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
import google.generativeai as genai

from .models import Product, CartItem, Order, OrderItem, QuizResult


# ----------------- КАТАЛОГ -----------------
def catalog_view(request):
    products = Product.objects.all()
    return render(request, 'catalog.html', {'products': products})


# ----------------- КОРЗИНА -----------------
@login_required
def cart(request):
    items = CartItem.objects.filter(user=request.user)

    total = sum(item.total_price() for item in items)

    discount = request.session.get('discount', 0)
    discount_amount = total * discount / 100
    final_price = total - discount_amount

    return render(request, 'cart.html', {
        'items': items,
        'total': total,
        'discount': discount,
        'final_price': final_price
    })


# ----------------- ДОБАВИТЬ В КОРЗИНУ -----------------
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    item, created = CartItem.objects.get_or_create(user=request.user, product=product)

    if not created:
        item.quantity += 1
        item.save()

    return redirect('cart')


# ----------------- УДАЛИТЬ -----------------
@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    item.delete()
    return redirect('cart')


# ----------------- ОБНОВИТЬ КОЛ-ВО -----------------
@login_required
def update_quantity(request, item_id):
    if request.method == 'POST':
        item = get_object_or_404(CartItem, id=item_id, user=request.user)
        quantity = int(request.POST.get('quantity', 1))

        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save()

    return redirect('cart')


# ----------------- ОФОРМЛЕНИЕ -----------------
@login_required
def checkout(request):
    items = CartItem.objects.filter(user=request.user)

    if not items.exists():
        return redirect('cart')

    total = sum(item.product.price * item.quantity for item in items)

    discount = request.session.get('discount', 0)
    discount_amount = total * discount / 100
    final_price = total - discount_amount

    if request.method == 'POST':
        order = Order.objects.create(
            user=request.user,
            total_price=final_price
        )

        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        items.delete()
        request.session['discount'] = 0  # сброс скидки

        return render(request, 'checkout_success.html', {'order': order})

    return render(request, 'checkout.html', {
        'items': items,
        'total': total,
        'discount': discount,
        'final_price': final_price
    })


# ----------------- ИСТОРИЯ ЗАКАЗОВ -----------------
@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders.html', {'orders': orders})


# ----------------- АВТОРИЗАЦИЯ -----------------
def register_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')

        if u and p:
            if not User.objects.filter(username=u).exists():
                User.objects.create_user(username=u, password=p)
                return redirect('login')

    return render(request, 'register.html')


def login_view(request):
    if request.method == 'POST':
        user = authenticate(
            request,
            username=request.POST.get('username'),
            password=request.POST.get('password')
        )

        if user:
            login(request, user)
            return redirect('catalog')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# ----------------- API ТОВАРОВ -----------------
def products_data(request):
    products = Product.objects.all()

    data = [
        {
            "id": p.id,
            "name": p.name,
            "price": p.price,
            "image_url": p.image_url
        }
        for p in products
    ]

    return JsonResponse(data, safe=False)


# ----------------- ЧАТ-БОТ -----------------
genai.configure(api_key="AIzaSyB5I5EZpFWPHH1BQl7MiKuYPHuSibEscR8")

@csrf_exempt
def chatbot_response(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_text = data.get('message', '')

        model = genai.GenerativeModel('gemini-3-flash-preview')
        response = model.generate_content(user_text)

        return JsonResponse({'reply': response.text})


# ----------------- ВИКТОРИНА -----------------
def calculate_discount(score):
    if score >= 3:
        return 20
    elif score >= 2:
        return 10
    return 0


@login_required
def quiz_view(request):
    if request.method == "POST":
        score = 0

        if request.POST.get("q1") == "a":
            score += 1
        if request.POST.get("q2") == "b":
            score += 1
        if request.POST.get("q3") == "c":
            score += 1

        discount = calculate_discount(score)

        QuizResult.objects.create(
            user=request.user,
            score=score,
            discount=discount
        )

        request.session['discount'] = discount

        return redirect('cart')

    return render(request, 'quiz.html')