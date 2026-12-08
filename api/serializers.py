
from rest_framework import serializers
from base.models import Account, Category, Expense, Budget


# 1. Account Serializer
class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ['id', 'name', 'balance']
        read_only_fields = ['id']


# 2. Category Serializer
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']
        read_only_fields = ['id']


# 3. Expense Serializer
class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = [
            'id',
            'account',
            'category',
            'type',
            'amount',
            'notes',
            'month',
            'year',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
        ]

    def validate_account(self, value):
        request = self.context['request']
        if value.owner_id != request.user.id:
            raise serializers.ValidationError(
                "You cannot use another user's account."
            )
        return value


# 4. Budget Serializer
class BudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Budget
        fields = [
            'id',
            'account',
            'category',
            'month',
            'year',
            'limit',
        ]
        read_only_fields = ['id']

    def validate_account(self, value):
        request = self.context['request']
        if value.owner_id != request.user.id:
            raise serializers.ValidationError(
                "You cannot use another user's account."
            )
        return value
