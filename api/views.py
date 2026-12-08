from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from base.models import Account, Category, Expense, Budget

from .serializers import (
    AccountSerializer,
    CategorySerializer,
    ExpenseSerializer,
    BudgetSerializer,
)
# 1. Account API
class AccountViewSet(viewsets.ModelViewSet):
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Account.objects.filter(
            owner=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


# 2. Category API
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]


# 3. Expense API
class ExpenseViewSet(viewsets.ModelViewSet):
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Expense.objects.filter(
            user=self.request.user,
            account__owner=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# 4. Budget API
class BudgetViewSet(viewsets.ModelViewSet):
    serializer_class = BudgetSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Budget.objects.filter(
            account__owner=self.request.user
        )
