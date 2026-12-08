from django.urls import path
from . import views

urlpatterns = [
    path('',views.home,name='home'),
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/create/', views.expense_create, name='expense_create'),
    path('expenses/<int:id>/update/', views.expense_update, name='expense_update'),
    path('expenses/<int:id>/delete/', views.expense_delete, name='expense_delete'),
    path('expense-report/', views.expense_report, name='expense_report'),
    

    path('budgets/', views.budget_list, name='budget_list'),
    path('budgets/create/', views.budget_create, name='budget_create'),
    path('budgets/<int:id>/update/', views.budget_update, name='budget_update'),
    path('budgets/<int:id>/delete/', views.budget_delete, name='budget_delete'),

    # Account URLs
    path('accounts/', views.account_list, name='account_list'),
    path('accounts/create/', views.account_create, name='account_create'),
    path('accounts/<int:id>/update/', views.account_update, name='account_update'),
    path('accounts/<int:id>/delete/', views.account_delete, name='account_delete'),

    # Category URLs
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.category_create, name='category_create'),
    path('categories/<int:id>/update/', views.category_update, name='category_update'),
    path('categories/<int:id>/delete/', views.category_delete, name='category_delete'),

]
