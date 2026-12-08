

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout,update_session_auth_hash
from django.contrib.auth.decorators import login_required

# Create your views here.

def ahome(request):
    return render(request,'ahome.html')

def signup(request):
    if request.method == 'POST':
        User.objects.create_user(
            first_name = request.POST['first_name'],
            last_name = request.POST['last_name'],
            email = request.POST['email'],
            username = request.POST['username'],
            password = request.POST['password']  
        )

        messages.success(request,'Registration Successful!.....')
        return redirect('signin')
    return render(request,'signup.html')

def signin(request):
    if request.method == 'POST':
        user = authenticate(request,
                            username = request.POST['username'],
                            password = request.POST['password']  
                            )
        if user:
            login(request,user)
            messages.success(request,'Login Successful!...')
            return redirect('home')
        else:
            messages.error(request,'Invalid username or password!....')
    return render(request,'signin.html')







@login_required(login_url='signin')
def profile(request):
    return render(request,'profile.html',{'user':request.user})  
# request.user ---> It is used to extract the data just like get_object_or_404

@login_required(login_url='signin')
def update_profile(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST['first_name']
        user.last_name = request.POST['last_name']
        user.email = request.POST['email']
        user.username = request.POST['username']

        user.save()
        messages.success(request,'Profile Updated Successfully!...')
        return redirect('profile')
    return render(request,'update_profile.html',{'user':request.user})  

@login_required(login_url='signin')
def update_password(request):
    if request.method == 'POST':
        user = request.user
        old_password = request.POST['old_password']
        new_password = request.POST['new_password']
        confirm_password = request.POST['confirm_password']

        if not user.check_password(old_password):
            messages.error(request,'Old Password is Wrong')
        elif new_password != confirm_password:
            messages.error(request,'New Passwords do not match')
        else:
            user.set_password(new_password)
            user.save()
            update_session_auth_hash(request,user)
            messages.success(request,'Password Updated Successfully!...')
            return redirect('profile')
    return render(request,'update_password.html',{'user':request.user})

@login_required(login_url='signin')
def signout(request):
    logout(request)
    messages.success(request,'Logged out Successfully!...')
    return redirect('signin')

