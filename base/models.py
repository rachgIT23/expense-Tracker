from django.db import models
from django.contrib.auth.models import User

# Account Model
class Account(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)   # multi-user support
    name = models.CharField(max_length=100)   # Example: "HDFC Bank", "Cash"
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return self.name

# Category Model
class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

# Expense Model
class Expense(models.Model):
    EXPENSE_TYPE = [
        ("Expense", "Expense"),
        ("Income", "Income"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="expenses")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="expenses")
    type = models.CharField(max_length=10, choices=EXPENSE_TYPE, default="Expense")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True, null=True)

    # Month + Year for filtering
    month = models.CharField(max_length=3, choices=[
        ("Jan", "January"), ("Feb", "February"), ("Mar", "March"), ("Apr", "April"),
        ("May", "May"), ("Jun", "June"), ("Jul", "July"), ("Aug", "August"),
        ("Sep", "September"), ("Oct", "October"), ("Nov", "November"), ("Dec", "December"),
    ])
    year = models.IntegerField(default=2025)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.category.name} - {self.amount} ({self.month} {self.year})"

# Budget Model
class Budget(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="budgets")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="budgets")
    month = models.CharField(max_length=3, choices=[
        ("Jan", "January"), ("Feb", "February"), ("Mar", "March"), ("Apr", "April"),
        ("May", "May"), ("Jun", "June"), ("Jul", "July"), ("Aug", "August"),
        ("Sep", "September"), ("Oct", "October"), ("Nov", "November"), ("Dec", "December"),
    ])
    year = models.IntegerField(default=2025)
    limit = models.DecimalField(max_digits=10, decimal_places=2)  # Budget limit

    def __str__(self):
        return f"Budget {self.category.name} - {self.limit} ({self.month} {self.year})"
