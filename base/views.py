from reportlab.lib.styles import ParagraphStyle
from django.shortcuts import render, redirect, get_object_or_404
from .models import Expense, Category, Account,Budget
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import datetime
from django.db.models import Sum
import json
from decimal import Decimal
import calendar
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from html import escape

@login_required(login_url='signin')


def home(request):
    # Get selected month from GET, else use current month
    selected_month = request.GET.get('month')
    current_year = datetime.now().year

    if selected_month:
        # If user selected month from dropdown, convert to int
        current_month = int(selected_month)
    else:
        current_month = datetime.now().month

    # Convert month number to abbreviation for filtering Expense
    month_abbr = calendar.month_abbr[current_month]

    # Filter expenses for that month
    expenses = Expense.objects.filter(user=request.user, month=month_abbr, year=current_year)
    total_expense = float(expenses.aggregate(total=Sum('amount'))['total'] or 0)

    # Budget per category (same as before)
    category_summary = []
    categories = Category.objects.all()
    for cat in categories:
        cat_expense = expenses.filter(category=cat).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        cat_expense = float(cat_expense)

        budget_obj = Budget.objects.filter(category=cat, month=month_abbr, year=current_year).first()
        cat_budget = float(budget_obj.limit) if budget_obj else 0

        if cat_budget > 0:
            percentage_used = round((cat_expense / cat_budget) * 100, 2)
            status = 'remaining' if cat_expense <= cat_budget else 'exceeded'
            remaining_value = float(cat_budget - cat_expense) if cat_expense <= cat_budget else float(cat_expense - cat_budget)
            bar_color = 'green' if status == 'remaining' else 'red'
        else:
            percentage_used = 0
            status = 'no_budget'
            remaining_value = 0
            bar_color = 'gray'

        category_summary.append({
            'category': cat.name,
            'spent': cat_expense,
            'budget': cat_budget,
            'percentage_used': percentage_used,
            'status': status,
            'remaining_value': remaining_value,
            'bar_color': bar_color
        })

    # Pie chart and account_summary (same as before)
    pie_data = []
    for cat in categories:
        spent = float(expenses.filter(category=cat).aggregate(total=Sum('amount'))['total'] or 0)
        if spent > 0:
            pie_data.append({'category': cat.name, 'value': spent})

    account_summary = []
    accounts = Account.objects.filter(owner=request.user)
    for acc in accounts:
        spent = float(expenses.filter(account=acc).aggregate(total=Sum('amount'))['total'] or 0)
        balance = float(acc.balance)
        remaining = balance - spent
        percentage_used = round((spent / balance) * 100, 2) if balance > 0 else 0
        bar_color = 'green' if remaining >= 0 else 'red'

        account_summary.append({
            'account': acc.name,
            'balance': balance,
            'spent': spent,
            'remaining': remaining,
            'percentage_used': percentage_used,
            'bar_color': bar_color
        })

    # Monthly highlights
    highlights = []
    last_month = current_month - 1 if current_month > 1 else 12
    last_month_year = current_year if last_month != 12 else current_year - 1

    for cat in categories:
        current_total = Expense.objects.filter(
            category=cat,
            month=calendar.month_abbr[current_month],
            year=current_year
        ).aggregate(total=Sum('amount'))['total'] or 0

        last_total = Expense.objects.filter(
            category=cat,
            month=calendar.month_abbr[last_month],
            year=last_month_year
        ).aggregate(total=Sum('amount'))['total'] or 0

        if last_total > 0:
            change_percent = ((current_total - last_total) / last_total) * 100
            if abs(change_percent) > 10:
                highlights.append({
                    'category': cat.name,
                    'change_percent': round(change_percent, 2),
                    'increase': change_percent > 0
                })

    # Check if there are no expenses
    no_expenses = not expenses.exists()

    months = [
    {'num': 1, 'name': 'January'},
    {'num': 2, 'name': 'February'},
    {'num': 3, 'name': 'March'},
    {'num': 4, 'name': 'April'},
    {'num': 5, 'name': 'May'},
    {'num': 6, 'name': 'June'},
    {'num': 7, 'name': 'July'},
    {'num': 8, 'name': 'August'},
    {'num': 9, 'name': 'September'},
    {'num': 10, 'name': 'October'},
    {'num': 11, 'name': 'November'},
    {'num': 12, 'name': 'December'},
]


    return render(request, 'home.html', {
        'report_expenses': expenses.select_related('category', 'account'),
        'report_categories': category_summary,
        'current_month': current_month,
        'current_year': current_year,
        'total_expense': total_expense,
        'category_summary_json': json.dumps(category_summary),
        'pie_expense_json': json.dumps(pie_data),
        'account_summary_json': json.dumps(account_summary),
        'highlights': highlights,
        'no_expenses': no_expenses,
        'months':months,
    })

# List all expenses
@login_required(login_url='signin')


def expense_list(request):
    user = request.user
    month = request.GET.get('month')
    current_year = datetime.now().year

    months = [
        {'num': 1, 'name': 'January'}, {'num': 2, 'name': 'February'},
        {'num': 3, 'name': 'March'}, {'num': 4, 'name': 'April'},
        {'num': 5, 'name': 'May'}, {'num': 6, 'name': 'June'},
        {'num': 7, 'name': 'July'}, {'num': 8, 'name': 'August'},
        {'num': 9, 'name': 'September'}, {'num': 10, 'name': 'October'},
        {'num': 11, 'name': 'November'}, {'num': 12, 'name': 'December'},
    ]

    if month:
        month_num = int(month)
    else:
        month_num = datetime.now().month

    # Convert to abbreviation if stored as string
    month_abbr = calendar.month_abbr[month_num]  # "Jan", "Feb", etc.

    expenses = Expense.objects.filter(user=user, month=month_abbr, year=current_year)

    # Add budget info
    for exp in expenses:
        budget = Budget.objects.filter(
            category=exp.category,
            account=exp.account,
            month=month_abbr,
            year=current_year
        ).first()
        if budget:
            total_spent = Expense.objects.filter(
                user=user,
                category=exp.category,
                account=exp.account,
                month=month_abbr,
                year=current_year
            ).aggregate(total=Sum('amount'))['total'] or 0
            exp.budget_limit = float(budget.limit)
            exp.total_spent = float(total_spent)
            remaining = exp.budget_limit - exp.total_spent
            
            

            if remaining >= 0:
                exp.status = "remaining"
                exp.value = remaining

                if (exp.budget_limit > 0 and
                    exp.total_spent >= exp.budget_limit * 0.8):
                    exp.status_color = "orange"
                else:
                    exp.status_color = "limegreen"

            else:
                exp.status = "exceeded"
                exp.value = -remaining
                exp.status_color = "red"

        else:
            exp.budget_limit = None
            exp.total_spent = None
            exp.status = None
            exp.value = None

    return render(request, 'expense_list.html', {
        'expenses': expenses,
        'months': months,
        'current_month': month_num,
        'current_year': current_year
    })

# Add a new expense
@login_required(login_url='signin')

def expense_create(request):
    categories = Category.objects.all()
    accounts = Account.objects.filter(owner=request.user)

    if request.method == 'POST':
        category_id = request.POST.get('category')
        account_id = request.POST.get('account')
        month = request.POST.get('month')
        year = datetime.now().year
        amount = Decimal(request.POST['amount'])
        notes = request.POST.get('note')

        # ✅ Budget check
        budget = Budget.objects.filter(
            account_id=account_id,
            category_id=category_id,
            month=month,
            year=year
        ).first()

        if budget:
            total_expense = Expense.objects.filter(
                account_id=account_id,
                category_id=category_id,
                month=month,
                year=year,
                user=request.user
            ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

            if total_expense + amount > budget.limit:
                messages.warning(
                    request,
                    f"⚠️ Warning: This expense makes total {total_expense + amount}, "
                    f"which exceeds your budget of {budget.limit}!"
                )

        # ✅ Save the expense
        Expense.objects.create(
            user=request.user,
            category_id=category_id,
            account_id=account_id,
            notes=notes,
            amount=amount,
            month=month,
            year=year
        )
        messages.success(request, "✅ Expense added successfully!")
        return redirect('expense_list')

    return render(request, 'expense_form.html', {
        'categories': categories,
        'accounts': accounts
    })

# Update an expens

@login_required(login_url='signin')
def expense_update(request, id):
    expense = get_object_or_404(Expense, id=id, user=request.user)
    categories = Category.objects.all()
    accounts = Account.objects.filter(owner=request.user)

    if request.method == 'POST':
        expense.notes = request.POST['note']   # ✅ same style as others
        expense.category = Category.objects.get(id=request.POST['category'])
        expense.account = Account.objects.get(id=request.POST['account'])
        expense.amount = request.POST['amount']
        expense.month = request.POST['month']
        expense.save()
        messages.success(request, "Expense updated successfully!")
        return redirect('expense_list')

    return render(request, 'expense_form.html', {
        'expense': expense,
        'categories': categories,
        'accounts': accounts
    })



# Delete an expense
@login_required(login_url='signin')
def expense_delete(request, id):
    expense = get_object_or_404(Expense, id=id, user=request.user)
    if request.method == 'POST':
        expense.delete()
        return redirect('expense_list')
    return render(request, 'expense_delete.html', {'expense': expense})


@login_required(login_url='signin')
def budget_list(request):
    budgets = Budget.objects.filter(account__owner=request.user)
    return render(request, 'budget_list.html', {'budgets': budgets})

# Create a new budget
@login_required(login_url='signin')
def budget_create(request):
    accounts = Account.objects.filter(owner=request.user)
    categories = Category.objects.all()
    if request.method == 'POST':
        Budget.objects.create(
            account=Account.objects.get(id=request.POST['account']),
            category=Category.objects.get(id=request.POST['category']),
            month=request.POST['month'],
            year=request.POST['year'],
            limit=request.POST['limit']
        )
        messages.success(request, "Budget set successfully!")
        return redirect('budget_list')
    return render(request, 'budget_form.html', {'accounts': accounts, 'categories': categories})

# Update budget
@login_required(login_url='signin')
def budget_update(request, id):
    budget = get_object_or_404(Budget, id=id, account__owner=request.user)
    accounts = Account.objects.filter(owner=request.user)
    categories = Category.objects.all()
    if request.method == 'POST':
        budget.account = Account.objects.get(id=request.POST['account'])
        budget.category = Category.objects.get(id=request.POST['category'])
        budget.month = request.POST['month']
        budget.year = request.POST['year']
        budget.limit = request.POST['limit']
        budget.save()
        messages.success(request, "Budget updated successfully!")
        return redirect('budget_list')
    return render(request, 'budget_form.html', {'budget': budget, 'accounts': accounts, 'categories': categories})

# Delete budget
@login_required(login_url='signin')
def budget_delete(request, id):
    budget = get_object_or_404(Budget, id=id, account__owner=request.user)
    budget.delete()
    messages.success(request, "Budget deleted!")
    return redirect('budget_list')


# ---------------- Account ----------------
@login_required(login_url='signin')
def account_list(request):
    accounts = Account.objects.filter(owner=request.user)
    return render(request, 'account_list.html', {'accounts': accounts})

@login_required(login_url='signin')
def account_create(request):
    if request.method == 'POST':
        name = request.POST['name']
        balance = request.POST['balance']
        Account.objects.create(owner=request.user, name=name, balance=balance)
        messages.success(request, "Account added successfully!")
        return redirect('account_list')
    return render(request, 'account_form.html')


@login_required(login_url='signin')
def account_delete(request, id):
    account = get_object_or_404(Account, id=id, owner=request.user)
    account.delete()
    messages.success(request, "Account deleted!")
    return redirect('account_list')

@login_required(login_url='signin')
def account_update(request, id):
    account = get_object_or_404(Account, id=id, owner=request.user)

    if request.method == 'POST':
        account.name = request.POST['name']
        account.balance = request.POST['balance']
        account.save()
        messages.success(request, "Account updated successfully!")
        return redirect('account_list')

    return render(request, 'account_form.html', {'account': account})

# ---------------- Category ----------------
@login_required(login_url='signin')
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'category_list.html', {'categories': categories})

@login_required(login_url='signin')
def category_create(request):
    if request.method == 'POST':
        name = request.POST['name']
        Category.objects.create(name=name)
        messages.success(request, "Category added successfully!")
        return redirect('category_list')
    return render(request, 'category_form.html')

@login_required(login_url='signin')
def category_update(request, id):
    category = get_object_or_404(Category, id=id)

    if request.method == 'POST':
        category.name = request.POST['name']
        category.save()
        messages.success(request, "Category updated successfully!")
        return redirect('category_list')

    return render(request, 'category_form.html', {'category': category})


@login_required(login_url='signin')
def category_delete(request, id):
    category = get_object_or_404(Category, id=id)
    category.delete()
    messages.success(request, "Category deleted!")
    return redirect('category_list')

@login_required(login_url='signin')
def expense_report(request):
    today = datetime.now()

    # Selected month and year
    try:
        month_num = int(request.GET.get('month', today.month))
        if not 1 <= month_num <= 12:
            month_num = today.month
    except ValueError:
        month_num = today.month

    try:
        year = int(request.GET.get('year', today.year))
        if not 2000 <= year <= 2100:
            year = today.year
    except ValueError:
        year = today.year

    month_abbr = calendar.month_abbr[month_num]
    month_name = calendar.month_name[month_num]

    # Only the logged-in user's expenses
    expenses = Expense.objects.filter(
        user=request.user,
        month=month_abbr,
        year=year
    ).select_related('category', 'account').order_by('-id')

    total_expense = expenses.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    # Category-wise report
    category_summary = list(
        expenses.values('category__name')
        .annotate(total=Sum('amount'))
        .order_by('category__name')
    )

    
    # Colorful PDF Download
    if request.GET.get('download') == 'pdf':
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = (
            f'attachment; filename="SmartSpend_{month_abbr}_{year}.pdf"'
        )

        doc = SimpleDocTemplate(
            response,
            pagesize=A4,
            leftMargin=35,
            rightMargin=35,
            topMargin=40,
            bottomMargin=45
        )

        navy = colors.HexColor("#172554")
        purple = colors.HexColor("#7C3AED")
        teal = colors.HexColor("#0F766E")
        light_blue = colors.HexColor("#EFF6FF")
        light_purple = colors.HexColor("#F5F3FF")
        light_green = colors.HexColor("#DCFCE7")
        text_color = colors.HexColor("#334155")

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'SmartSpendTitle',
            parent=styles['Title'],
            fontSize=21,
            leading=27,
            textColor=colors.white,
            spaceAfter=0
        )

        section_style = ParagraphStyle(
            'SmartSpendSection',
            parent=styles['Heading2'],
            fontSize=13,
            textColor=purple,
            spaceBefore=12,
            spaceAfter=10
        )

        normal_style = ParagraphStyle(
            'SmartSpendNormal',
            parent=styles['Normal'],
            fontSize=9,
            leading=13,
            textColor=text_color
        )

        elements = []

        # Colorful header
        header = Table([[
            Paragraph("SmartSpend | Expense Report", title_style)
        ]], colWidths=[doc.width])

        header.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), navy),
            ('TOPPADDING', (0, 0), (-1, -1), 20),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
            ('LEFTPADDING', (0, 0), (-1, -1), 18),
        ]))

        elements.append(header)
        elements.append(Spacer(1, 18))

        elements.append(Paragraph(
            f"<b>Report Period:</b> {month_name} {year}",
            normal_style
        ))
        elements.append(Spacer(1, 15))

        # Green total expense summary
        total_style = ParagraphStyle(
            'SmartSpendTotal',
            parent=normal_style,
            fontSize=16,
            leading=22,
            textColor=teal
        )

        summary = Table([[
            Paragraph("<b>TOTAL MONTHLY EXPENSES</b>", normal_style),
            Paragraph(
                f"<b>INR {total_expense:,.2f}</b>",
                total_style
            )
        ]], colWidths=[
            doc.width * 0.48,
            doc.width * 0.52
        ])

        summary.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), light_green),
            ('TOPPADDING', (0, 0), (-1, -1), 16),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 16),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ]))

        elements.append(summary)
        elements.append(Spacer(1, 20))

        # Category-wise spending
        elements.append(Paragraph(
            "Category-wise Spending",
            section_style
        ))

        category_data = [['Category', 'Total Spent (INR)']]

        for item in category_summary:
            category_data.append([
                Paragraph(
                    escape(
                        item['category__name'] or 'Uncategorized'
                    ),
                    normal_style
                ),
                f"{item['total']:,.2f}"
            ])

        category_table = Table(
            category_data,
            colWidths=[
                doc.width * 0.60,
                doc.width * 0.40
            ],
            repeatRows=1
        )

        category_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), purple),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1),
             [colors.white, light_purple]),
            ('LINEBELOW', (0, 0), (-1, 0), 1, purple),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))

        elements.append(category_table)
        elements.append(Spacer(1, 20))

        # Detailed transactions
        elements.append(Paragraph(
            "Detailed Expense Transactions",
            section_style
        ))

        transaction_data = [[
            'Category',
            'Account',
            'Amount (INR)',
            'Notes'
        ]]

        for exp in expenses:
            transaction_data.append([
                Paragraph(
                    escape(exp.category.name),
                    normal_style
                ),
                Paragraph(
                    escape(exp.account.name),
                    normal_style
                ),
                f"{exp.amount:,.2f}",
                Paragraph(
                    escape(exp.notes or '-'),
                    normal_style
                )
            ])

        transaction_table = Table(
            transaction_data,
            colWidths=[
                doc.width * 0.22,
                doc.width * 0.24,
                doc.width * 0.18,
                doc.width * 0.36
            ],
            repeatRows=1
        )

        transaction_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), teal),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1),
             [colors.white, light_blue]),
            ('TOPPADDING', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 9),
            ('LEFTPADDING', (0, 0), (-1, -1), 7),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))

        elements.append(transaction_table)

        # Footer on every PDF page
        def add_footer(canvas, doc):
            canvas.saveState()
            canvas.setStrokeColor(purple)
            canvas.line(35, 34, A4[0] - 35, 34)

            canvas.setFont('Helvetica', 8)
            canvas.setFillColor(text_color)

            canvas.drawString(
                35, 22,
                "SmartSpend | Financial Report"
            )

            canvas.drawRightString(
                A4[0] - 35,
                22,
                f"Page {doc.page}"
            )

            canvas.restoreState()

        doc.build(
            elements,
            onFirstPage=add_footer,
            onLaterPages=add_footer
        )

        return response


    months = [
        {'num': i, 'name': calendar.month_name[i]}
        for i in range(1, 13)
    ]

    return render(request, 'expense_report.html', {
        'expenses': expenses,
        'total_expense': total_expense,
        'category_summary': category_summary,
        'selected_month': month_num,
        'selected_year': year,
        'month_name': month_name,
        'months': months,
    })
