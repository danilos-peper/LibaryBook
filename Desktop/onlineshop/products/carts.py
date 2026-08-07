from decimal import Decimal
from django.conf import settings
from .models import Sneaker

class Cart:
    def __init__(self, request):
        """Ініціалізація кошика з сесії"""
        self.session = request.session
        cart = self.session.get('cart')
        if not cart:
            cart = self.session['cart'] = {}
        self.cart = cart

    def add(self, sneaker, quantity=1, override_quantity=False):
        """Додавання товару до кошика або оновлення його кількості"""
        sneaker_id = str(sneaker.id)
        if sneaker_id not in self.cart:
            self.cart[sneaker_id] = {
                'quantity': 0,
                'price': str(sneaker.price)
            }
        
        if override_quantity:
            self.cart[sneaker_id]['quantity'] = quantity
        else:
            self.cart[sneaker_id]['quantity'] += quantity
        self.save()

    def save(self):
        """Збереження змін у сесії"""
        self.session.modified = True

    def remove(self, sneaker):
        """Видалення товару з кошика"""
        sneaker_id = str(sneaker.id)
        if sneaker_id in self.cart:
            del self.cart[sneaker_id]
            self.save()

    def __iter__(self):
        """Перебір товарів у кошику та отримання їх з бази даних"""
        sneaker_ids = self.cart.keys()
        sneakers = Sneaker.objects.filter(id__in=sneaker_ids)
        
        cart = self.cart.copy()
        for sneaker in sneakers:
            cart[str(sneaker.id)]['sneaker'] = sneaker

        for item in cart.values():
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            yield item

    def __len__(self):
        """Підрахунок загальної кількості товарів у кошику"""
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        """Підрахунок загальної вартості кошика"""
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())

    def clear(self):
        """Очищення кошика"""
        del self.session['cart']
        self.save()