from csv import DictReader
from io import TextIOWrapper

from django.contrib.auth.models import User

from shopapp.models import Product, Order


def save_csv_file(read_file, encoding, user):

    csv_file = TextIOWrapper(
        read_file, encoding=encoding,
    )
    #user_pk = User.objects.first()
    pk = User.objects.get(pk=user)
    reader = DictReader(csv_file, delimiter=",")

    products = []

    for row in reader:
        if row and any(row.values()):
            products.append(Product(name=row["name"],
                                    description=row["description"],
                                    price=row["price"],
                                    discount=row["discount"],
                                    created_by=pk)) # юзера взяла того, под которым заходим в приложение

    imported_count = 0

    for product in products:
        try:
            product.save()

            imported_count += 1
        except Exception as e:
            print(f"error {e}")
            continue

    return products


def save_orders_from_csv(
        read_file, encoding,#user
):
    csv_file = TextIOWrapper(
        read_file, encoding=encoding,
    )

    orders = []

    reader = DictReader(csv_file, delimiter=";")

    for row in reader:
        products = row["products"]
        prod = [p for p in products if p.isdigit()]
        if row and any(row.values()):
            #product = [Product.objects.get(pk=obj) for obj in row["products"]] # это лишнее, на сдачу работы стереть
            #product = Product.objects.filter(pk__in=pk).values_list("pk", flat=True) # это тоже лишнее
            product = Product.objects.filter(pk__in=prod)
            user = User.objects.get(pk=row["user"])
            orders.append(Order(delivery_address=row["delivery_address"],
                                promocode=row["promocode"],
                                #user=User.objects.get(pk=user),# можно было тащить юзера, под которым вошли в приложение
                                user=user, # а можно передать в файлике
                                ))

            for order in orders:
                order.save()
                try:
                    order.products.set(product)
                except Exception as e:
                    print(f"error {e}")

    return orders

