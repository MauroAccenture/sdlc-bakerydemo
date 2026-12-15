from django.urls import path

from . import views

app_name = "cart"

urlpatterns = [
    path("", views.cart_view, name="cart"),
    path("add/<int:page_id>/", views.add_view, name="add"),
    path("update/<int:page_id>/", views.update_view, name="update"),
    path("remove/<int:page_id>/", views.remove_view, name="remove"),
    path("checkout/", views.checkout_view, name="checkout"),
    path(
        "confirmation/<str:order_number>/",
        views.order_confirmation_view,
        name="order_confirmation",
    ),
]
