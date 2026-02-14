"""
Представление товаров и заказов.

Все товары и заказы для интернет-магазина
"""
import logging
import random
from timeit import default_timer
from csv import DictWriter

from django.contrib.auth.models import User
from django.http import HttpResponse, HttpRequest, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, reverse, get_object_or_404
from django.urls import reverse_lazy
from django.views import View
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.contrib.syndication.views import Feed
from django.core.cache import cache

from rest_framework.viewsets import ModelViewSet
from rest_framework.parsers import MultiPartParser
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework.decorators import action, parser_classes
from django.utils.encoding import smart_str

from .forms import ProductForm
from .models import Product, Order, ProductImages
from .serializers import ProductSerializer, OrderSerializer
from .common import save_csv_file, save_orders_from_csv


logger = logging.getLogger(__name__)


@extend_schema(description="Product view CRUD")
class ProductViewSet(ModelViewSet):
    """
    Представления для Product
    Полный CRUD для товаров
    """
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [
        SearchFilter,
        OrderingFilter,
    ]
    search_fields = ["name", "price", "description",]
    ordering_fields = ["name",
                       "price",
                       "pk",
                       ]


    @extend_schema(
        summary="Get one product by ID",
        description="Retrievers product,  return 404 if not found",
        responses={
            200: ProductSerializer,
            404: OpenApiResponse(ProductSerializer),
        }
    )
    def retrieve(self, *args, **kwargs):
        return super().retrieve(*args, ** kwargs)


    @extend_schema(
        summary="Create new product",
        description="Created new product, return 400 if impossible to create",
        responses={
            201: ProductSerializer,
            400: OpenApiResponse(description="Product not created"),
        }
    )
    def create(self, *args, **kwargs):
        return super().create(* args, ** kwargs)


    @extend_schema(
        summary="Get all products",
        description="Get product list with all products, return 404 if not found",
        responses={
            200: ProductSerializer,
            404: OpenApiResponse(description="Products not found"),
        }

    )


    @method_decorator(cache_page(60 * 2))
    def list(self, *args, **kwargs):
        print("My list")
        return super().list(* args, ** kwargs)


    @action(methods=["get"], detail=False)
    def download_csv(self, request: Request):
        response = HttpResponse(content_type="text/csv")
        filename = "product-export-csv"
        response["Content-Disposition"] = f"attachment; filename={filename}"
        queryset = self.filter_queryset(self.get_queryset())
        fields = ["name",
                  "price",
                  "description",
                  "discount",
                  ]
        queryset = queryset.only(*fields)
        writer = DictWriter(response, fieldnames=fields)
        writer.writeheader()

        for product in queryset:
            writer.writerow({
                field: getattr(product, field)

                for field in fields
            })

        return response


    @action(methods=["post"],
            detail=False,
            parser_classes=[MultiPartParser],
            )
    def upload_csv(self, request: Request):
        products = save_csv_file(
            request.FILES["file"].file,
            encoding='utf-8',
            user=request.user.pk,
        )

        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)


@extend_schema(description="Order view CRUD")
class OrderViewSet(ModelViewSet):
    """
    Представление для Order
    Полный CRUD для заказов
    """
    queryset = (Order.objects
              .select_related("user")
              .prefetch_related("products")
              .all()
              )
    serializer_class = OrderSerializer
    filter_backends = [
        DjangoFilterBackend,
        OrderingFilter,
    ]
    filterset_fields = [
        "delivery_address",
        "promocode",
        "user",
        "products",
    ]
    ordering_fields = [
        "delivery_address",
        "promocode",
        "created_at",
        "user",
        "pk",
    ]


    @extend_schema(
        summary="Get one order by ID",
        description="Retrievers order by id, return 404 if not found",
        responses={
            200: OrderSerializer,
            404: OpenApiResponse(OrderSerializer),
        }
    )
    def retrieve(self, *args, **kwargs):
        return super().retrieve(* args, ** kwargs)


    @extend_schema(
        summary="Create new order",
        description="Created new order, return 400 if impossible to create",
        responses={
            201: OrderSerializer,
            400: OpenApiResponse(description="Order not created"),
        }
    )
    def create(self, *args, **kwargs):
        return super().create(* args, ** kwargs)


    @extend_schema(
        summary="Get all orders",
        description="Get order list with all orders, return 404 if not found",
        responses={
            200: OrderSerializer,
            404: OpenApiResponse(description="Orders not found"),
        }
    )
    def list(self, *args, **kwargs):
        return super().list(* args, ** kwargs)


    @action(methods=["get"], detail=False)
    def download_csv_order(self, request: Request):
        response = HttpResponse(content_type="text/csv")
        filename = "order-export-csv"
        response["Content-Disposition"] = f"attachment; filename={filename}"

        queryset = (Order.objects.select_related("user").prefetch_related("products"))

        fields = ["delivery_address",
                  "promocode",
                  "user",
                  "products",
                  ]
        writer = DictWriter(response, fieldnames=fields)
        writer.writeheader()

        for order in queryset:
            prod_name = [smart_str(prod.name) for prod in order.products.all()]
            prod_str = ",".join(prod_name)
            row = {
                "delivery_address":smart_str(order.delivery_address),
                "promocode":smart_str(order.promocode),
                "user": order.user,
                "products":prod_str,
            }
            writer.writerow(row)


        return response


    @action(methods=["post"],
            detail=False,
            parser_classes=[MultiPartParser])
    def upload_csv_order(self, request: Request):
        orders = save_orders_from_csv(
            request.FILES["file"].file,
            encoding=request.encoding,
        )
        serializer = self.get_serializer(orders, many=True)
        return Response(serializer.data)


class ShopIndexView(View):
    @method_decorator(cache_page(60 * 2))
    def get(self, request: HttpRequest) -> HttpResponse:
        products = [
            ('Laptop', 1999),
            ('Desktop', 2999),
            ('Smartphone', 999),
        ]
        context = {
            "time_running": default_timer(),
            "products": products,
            "items": 1,
        }
        logger.info("Product list ")
        return render(request, 'shopapp/shop-index.html', context=context)


class ProductDetailsView(DetailView):
    template_name = "shopapp/products-details.html"
    #model = Product
    queryset = Product.objects.prefetch_related("images")
    context_object_name = "product"


class ProductsListView(ListView):
    template_name = "shopapp/products-list.html"
    # model = Product
    context_object_name = "products"
    queryset = Product.objects.filter(archived=False)


class ProductCreateView(PermissionRequiredMixin, CreateView):
    permission_required = ["shopapp.add_product"]
    model = Product
    #fields = "name", "price", "description", "discount", "preview"
    success_url = reverse_lazy("shopapp:products_list")
    form_class = ProductForm

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        self.object = form.save()
        response = super().form_valid(form)
        for image in form.files.getlist("images"):
            ProductImages.objects.create(
                product=self.object,
                image=image,
            )
        return response


class ProductUpdateView(UserPassesTestMixin, UpdateView):

    def test_func(self):
        return ((self.get_object().created_by_id == self.request.user.pk) or
                (self.request.user.has_perm("shopapp.change_product") ) or
                self.request.user.is_superuser)



    model = Product
    #fields = "name", "price", "description", "discount", "preview"
    template_name_suffix = "_update_form"
    form_class = ProductForm


    def form_valid(self, form):
        response = super().form_valid(form)
        for image in form.files.getlist("images"):
            ProductImages.objects.create(
                product=self.object,
                image=image,
            )

        return response


    def get_success_url(self):
        return reverse(
            "shopapp:product_details",
            kwargs={"pk": self.object.pk},
        )

    def form_valid(self, form):
        response = super().form_valid(form)
        for image in form.files.getlist("images"):
            ProductImages.objects.create(
                product=self.object,
                image=image,
            )

        return response


class ProductDeleteView(DeleteView):
    model = Product
    success_url = reverse_lazy("shopapp:products_list")

    def form_valid(self, form):
        success_url = self.get_success_url()
        self.object.archived = True
        self.object.save()
        return HttpResponseRedirect(success_url)


class LatestProductsFeed(Feed):
    title = "Blog articles (latest)"
    description = "Updates and addition blog articles"
    link = reverse_lazy("shopapp:products_list")


    def items(self):
        return Product.objects.filter(archived=False).order_by("-created_at")


    def item_title(self, item:Product):
        return item.name


    def item_description(self, item:Product):
        return item.description


    def item_link(self, item:Product):
        return reverse("shopapp:product_details", kwargs={"pk":item.pk})


class OrdersListView(LoginRequiredMixin, ListView):
    queryset = (
        Order.objects
        .select_related("user")
        .prefetch_related("products")
    )


class OrderDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "shopapp.view_order"
    queryset = (
        Order.objects
        .select_related("user")
        .prefetch_related("products")
    )


class OrderCreateView(CreateView):
    model = Order
    fields ="delivery_address", "promocode", "user", "products"
    success_url = reverse_lazy("shopapp:orders_list")



class OrderUpdateView(UpdateView):
    model = Order
    fields = "delivery_address", "promocode", "user", "products"
    template_name_suffix = "_update_form"

    def get_success_url(self):
        return reverse(
            "shopapp:order_details",
            kwargs={"pk": self.object.pk},
        )


class OrderDeleteView(DeleteView):
    model = Order
    success_url = reverse_lazy("shopapp:orders_list")


class ProductsDataExportView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        products = Product.objects.order_by("pk").all()
        products_data = [
            {
                "pk": product.pk,
                "name": product.name,
                "price": product.price,
                "archived": product.archived,
            }
            for product in products
        ]
        product = products_data[0]
        elem = product["name"]
        print(elem)
        return JsonResponse({"products": products_data})


class OrdersExportView(UserPassesTestMixin, View):

    def test_func(self):
        return self.request.user.is_staff

    def get(self, request:HttpRequest) ->JsonResponse:

        orders = (Order.objects
                  .select_related("user")
                  .prefetch_related("products")
                  .order_by("pk").all()
                  )

        orders_data = [
            {
                "pk":order.pk,
                "delivery_address":order.delivery_address,
                "promocode":order.promocode,
                "user":order.user.id,
                "products":[
                    product.id
                    for product in order.products.all()
                ],
            }

            for order in orders
       ]
        return JsonResponse({"orders":orders_data})


class UserOrdersListView(LoginRequiredMixin, ListView):
    model = User
    #template_name = "shopapp/userorder_list.html"
    context_object_name = "order_user"


    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.owner = get_object_or_404(User, pk=self.kwargs.get("user_id"))


    def get_queryset(self):
        queryset = (
            Order.objects
            .select_related("user")
            .prefetch_related("products")
        ).filter(user=self.owner)

        return queryset


    def get_context_data(
        self, **kwargs
    ):
        context = super().get_context_data(**kwargs)

        context["current_user"] = self.owner

        return context


class UserProductDataExportView(View):
    def get(self, request: HttpRequest)->JsonResponse:
        cache_key = "product_export_data"
        product_data = cache.get(cache_key)
        if product_data is None:
            products = Product.objects.order_by("pk").all()
            product_data = [
                {
                    "pk": product.pk,
                    "name": product.name,
                    "price": product.price,
                    "archived": product.archived,
                }
                for product in products
            ]
            cache.set(cache_key, product_data, 100)
        return JsonResponse({"products": product_data})


class UserOrdersExportView(View):
    def get(self, request: HttpRequest, user_id)-> JsonResponse:
        cache_key = f"orders_data_export_{user_id}"
        order_data = cache.get(cache_key)
        if order_data is None:
            user = get_object_or_404(User, pk=user_id)

            orders = (
                Order.objects
                .filter(user=user)
                .prefetch_related("products")
                .order_by("pk")
            )

            order_data = OrderSerializer(orders, many=True).data
            cache.set(cache_key, order_data, 100)
        return JsonResponse({"orders":order_data})

