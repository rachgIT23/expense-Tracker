
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    AccountViewSet,
    CategoryViewSet,
    ExpenseViewSet,
    BudgetViewSet,
)

router = DefaultRouter()

router.register(
    'accounts',
    AccountViewSet,
    basename='account'
)

router.register(
    'categories',
    CategoryViewSet,
    basename='category'
)

router.register(
    'expenses',
    ExpenseViewSet,
    basename='expense'
)

router.register(
    'budgets',
    BudgetViewSet,
    basename='budget'
)

urlpatterns = [
    path('', include(router.urls)),
]
