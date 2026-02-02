from django.http import HttpResponse,JsonResponse
from django.shortcuts import redirect,render
from django.contrib import messages
from pymongo.errors import DuplicateKeyError
from tm.settings import db 

def indexhomeview(request):
	return render(request,"index.html")
def aboutview(request):
	return render(request,"about.html")
def contactview(request):
	return render(request,"contact.html")
def loginview(request):
	return render(request,"login.html")
def registerview(request):
	return render(request,"register.html")

#Collections

users_collection = db["users"] 
contact_collection = db['contact']


def registerdbview(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("your_email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "register.html")

        try:
            users_collection.insert_one({
                "username": username,
                "email": email,
                "password": password,  # Ideally hashed
            })
            messages.success(request, "Registration successful! Please login.")
            return redirect("login")
        except DuplicateKeyError:
            messages.error(request, "Email already exists.")
        except Exception as e:
            messages.error(request, f"Error: {str(e)}")

    return render(request, "register.html")



def logincheck(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Check user credentials
        user = users_collection.find_one({"username": username, "password": password})

        if user:
            # Store session data
            request.session["username"] = user["username"]
            request.session["role"] = user.get("role", "user")  # Default role is 'user'

            # Redirect based on role
            if user.get("role") == "admin":
                #messages.success(request, f"Welcome Admin {user['username']}!")
                return redirect("adminhome")
            else:
                #messages.success(request, f"Welcome {user['username']}!")
                return redirect("userhome")
        else:
            messages.error(request, "Invalid username or password.")
    
    return render(request, "login.html")



def contactdbview(request):
    success = False
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        
        # Insert data into MongoDB
        contact_collection.insert_one({
            "name": name,
            "email": email,
            "message": message
        })
        success = True  # Indicate success

    return render(request, 'contact.html', {"success": success})

