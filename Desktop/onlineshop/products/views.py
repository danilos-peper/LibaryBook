import os
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.conf import settings
from .models import Sneaker, Brand, Category, Order, OrderItem

class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('cart')
        if not cart:
            cart = self.session['cart'] = {}
        self.cart = cart

    def add(self, sneaker, quantity=1, size='42', override_quantity=False):
        item_id = f"{sneaker.id}_{size}"
        if item_id not in self.cart:
            self.cart[item_id] = {
                'quantity': 0,
                'price': str(sneaker.price),
                'size': size,
                'sneaker_id': sneaker.id
            }
        if override_quantity:
            self.cart[item_id]['quantity'] = quantity
        else:
            self.cart[item_id]['quantity'] += quantity
        self.save()

    def save(self):
        self.session.modified = True

    def remove(self, item_id):
        if item_id in self.cart:
            del self.cart[item_id]
            self.save()

    def __iter__(self):
        cart = self.cart.copy()
        for item_id, item in cart.items():
            sneaker = get_object_or_404(Sneaker, id=item['sneaker_id'])
            item['sneaker'] = sneaker
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            item['item_id'] = item_id
            yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())

    def clear(self):
        del self.session['cart']
        self.save()


def product_list(request):
    brands = Brand.objects.all()
    categories = Category.objects.all()
    sneakers = Sneaker.objects.all()

    query = request.GET.get('q', '')
    if query:
        sneakers = sneakers.filter(title__icontains=query)

    selected_brand = request.GET.get('brand')
    if selected_brand:
        brand_obj = Brand.objects.filter(id=selected_brand).first()
        if brand_obj:
            sneakers = sneakers.filter(brand=brand_obj)

    selected_category = request.GET.get('category')
    if selected_category:
        category_obj = Category.objects.filter(id=selected_category).first()
        if category_obj:
            sneakers = sneakers.filter(category=category_obj)

    for sneaker in sneakers:
        if sneaker.image:
            full_path = os.path.join(settings.MEDIA_ROOT, sneaker.image.name)
            sneaker.image_missing = not os.path.exists(full_path)
        else:
            sneaker.image_missing = True

    context = {
        'sneakers': sneakers,
        'brands': brands,
        'categories': categories,
        'cart': Cart(request),
        'query': query,
        'selected_brand': selected_brand,
        'selected_category': selected_category,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    sneaker = get_object_or_404(Sneaker, slug=slug)

    if sneaker.image:
        full_path = os.path.join(settings.MEDIA_ROOT, sneaker.image.name)
        sneaker.image_missing = not os.path.exists(full_path)
    else:
        sneaker.image_missing = True
        
    context = {
        'sneaker': sneaker,
        'cart': Cart(request),
    }
    return render(request, 'products/product_detail.html', context)


def cart_detail(request):
    cart = Cart(request)
    return render(request, 'products/cart.html', {'cart': cart})


@require_POST
def cart_add(request, sneaker_id):
    cart = Cart(request)
    sneaker = get_object_or_404(Sneaker, id=sneaker_id)
    size = request.POST.get('size', '42')
    cart.add(sneaker=sneaker, quantity=1, size=size)
    return redirect('cart_detail')


def cart_remove(request, item_id):
    cart = Cart(request)
    cart.remove(item_id)
    return redirect('cart_detail')


def order_create(request):
    cart = Cart(request)
    if len(cart) == 0:
        return redirect('product_list')

    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        if first_name and last_name and phone:
            order = Order.objects.create(
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone=phone,
                address=address
            )

            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    sneaker=item['sneaker'],
                    price=item['price'],
                    quantity=item['quantity'],
                    size=item['size']
                )

            cart.clear()
            request.session['order_id'] = order.id
            return redirect('order_payment')

    return render(request, 'products/order_create.html', {'cart': cart})


def order_payment(request):
    order_id = request.session.get('order_id')
    if not order_id:
        return redirect('product_list')
        
    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        order.status = 'paid_pending_approval'
        order.save()
        
        if 'order_id' in request.session:
            del request.session['order_id']
            
        return render(request, 'products/order_created.html', {'order': order})

    return render(request, 'products/order_payment.html', {'order': order})