import json
from datetime import datetime
from random import choices
from string import ascii_letters
from typing import List, Dict

from django.contrib.auth.models import User, Permission
from django.test import TestCase
from django.urls import reverse

from shopapp.models import Order, Product
from django.conf import settings


class ProductCreateViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(username="Bob", password="1998Tobik")
        cls.permission = Permission.objects.get(codename="add_product")
        cls.user.user_permissions.add(cls.permission)


    @classmethod
    def tearDownClass(cls):
        cls.user.delete()


    def setUp(self):
        self.product_name = "".join(choices(ascii_letters, k=10))
        Product.objects.filter(name=self.product_name).delete()


    def test_create_product(self):
        response = self.client.post(
            reverse("shopapp:product_create"),
                    {
                            "name":self.product_name,
                            "price":"1200.0",
                            "description":"very nice",
                            "discount":"12",
                            "created_by_id":self.user.pk,
                     }
        )

        self.assertEqual(response.status_code, 302)


class ProductsDetailViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(username="Bob", password="1998Bobik")
        cls.product = Product.objects.create(name="Table",
                                             created_by_id=cls.user.pk)

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()
        cls.product.delete()


    def test_product_detail(self):
        response = self.client.get(reverse("shopapp:product_details", kwargs={"pk":self.product.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Table")
        self.assertTrue(Product.objects.filter(name="Table").exists())


class OrderDetailViewTestCase(TestCase):#для homework11

    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(username="Bob", password="1998Bobik")
        cls.permission = Permission.objects.get(codename="view_order")
        cls.user.user_permissions.add(cls.permission)


    @classmethod
    def tearDownClass(cls):
        cls.user.delete()


    def setUp(self):
        self.client.force_login(self.user)

        self.order = Order.objects.create(delivery_address="Brest",
                                          promocode="sale2025",
                                          user=User.objects.get(pk=self.user.pk),
                                          )


    def tearDown(self):
        self.order.delete()


    def test_get_order(self):
        response = self.client.get(
            reverse("shopapp:order_details", kwargs={"pk": self.order.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.delivery_address)#поле доставки есть
        self.assertContains(response, "Brest")#доставка соответствует переданному значению
        self.assertContains(response, self.order.promocode)#это смотрим, что поле промокод есть вообще
        self.assertContains(response, "sale2025")#смотрим, что прокод равен тому, который передавали
        self.assertContains(response, f"Order #{self.order.pk}")# проверяем всю строку с id
        self.assertContains(response, self.order.pk) # id тот, который мы передавали
        self.assertTemplateUsed(response, "shopapp/order_detail.html")#проверили шаблончик
        self.assertEqual(response.context.get("order").pk, self.order.pk)#и еще раз id



class ProductListViewTestCase(TestCase):
    fixtures = [

        "users-fixture.json",
        "products-fixture.json",
        "groups-fixture.json",

    ]

    def test_products_list(self):
        response = self.client.get(reverse("shopapp:products_list"))
        self.assertQuerySetEqual(
            qs=Product.objects.filter(archived=False).all(),

            values=[p.pk for p in response.context["products"]],
            transform=lambda p: p.pk,
        )
        self.assertTemplateUsed(response, "shopapp/products-list.html")


class OrderListViewTestCase(TestCase):

    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(username="Bob", password="1998Bobik")


    @classmethod
    def tearDownClass(cls):
        cls.user.delete()


    def setUp(self):
        self.client.force_login(self.user)


    def test_order_list(self):

        response = self.client.get(reverse("shopapp:orders_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Orders")
        self.assertTemplateUsed(response, "shopapp/order_list.html")
        self.assertNotContains(response, "Products")


    def test_not_authenticate(self):
        self.client.logout()
        response = self.client.get(reverse("shopapp:orders_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(str(settings.LOGIN_URL), response.url)
        self.assertNotEqual(response.status_code, 200)


class ProductsExportTestCase(TestCase):
    fixtures = [
        "products-fixture.json",
        "users-fixture.json",
        "groups-fixture.json",
    ]

    def test_products_export(self):
        response = self.client.get(
            reverse("shopapp:products_export")
        )
        products = Product.objects.order_by("pk").all()
        products_data = [
            {
                "pk":product.pk,
                "name":product.name,
                "price":str(product.price),
                "discount":product.discount,
                "archived":product.archived,
            }
            for product in products
        ]
        response_data = response.json()
        self.assertEqual(response_data["products"], products_data)


class OrdersExportTestCase(TestCase):

    fixtures = [
        "orders-fixture.json",
        "products-fixture.json",
        "users-fixture.json",
        "groups-fixture.json",
    ]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(username="Bob", password="1998Bobik", is_staff=True)


    @classmethod
    def tearDownClass(cls):
        cls.user.delete()


    def setUp(self):
        self.client.force_login(self.user)

    def test_order_export(self):

        response = self.client.get(
            reverse("shopapp:orders_export"),

        )
        self.assertEqual(response.status_code, 200)


        orders = (Order.objects
                  .select_related("user")
                  .prefetch_related("products")
                  .order_by("pk").all()
                  )

        order_data = [
            {
                "pk":order.pk,
                "delivery_address":order.delivery_address,
                "promocode":order.promocode,
                "user":order.user.id,
                "products":[
                    product.id  for product in order.products.all()],
         }

            for order in orders
        ]

        response_data = response.json()

        self.assertEqual(response_data["orders"], order_data)# проверка по условию
        self.assertEqual(response_data["orders"][0]["pk"], 1)# эта и ниже - проверка по моей инициативе
        self.assertEqual(response_data["orders"][0]["products"], [])
        self.assertIsInstance(response_data, Dict)
        self.assertContains(response, "SALE123")
        self.assertNotContains(response, "Desktop")


    def test_without_auth(self):
        self.client.logout()
        response = self.client.get(
            reverse("shopapp:orders_export"),
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn(str(settings.LOGIN_URL), response.url)
        self.assertNotEqual(response.status_code, 200)
