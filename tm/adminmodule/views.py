from django.http import HttpResponse,JsonResponse
from django.shortcuts import redirect,render
from pymongo import MongoClient
from datetime import datetime, date

client = MongoClient('mongodb://localhost:27017/')  # Update the URI as per your MongoDB setup
db = client['INFS740_TaskManagement']
users_collection = db["users"] 
def adminhome(request):
	return render(request,"homepage.html")
def viewusers(request):
	 users = list(users_collection.find({"username": {"$ne": "admin"}}, {'_id': 0}))  # Exclude the `_id` field if not required
	 return render(request, 'new.html', {'users': users})

def user_dashboard(request, username):
    # Fetch user details
    user = db.users.find_one({"username": username})
    
    if not user:
        return render(request, "error.html", {"message": "User not found."})
    
    now = datetime.now()

    # Aggregate tasks for the user
    tasks = list(db.tasks.find({"username": username}))
    print(tasks)
    completed_tasks = sum(1 for task in tasks if task.get("completed"))
    overdue_tasks = sum(
        1 for task in tasks if not task.get("completed") and datetime.strptime(task["deadline"], "%Y-%m-%d") < now
    )
    upcoming_tasks = sum(
        1 for task in tasks if not task.get("completed") and datetime.strptime(task["deadline"], "%Y-%m-%d") >= now
    )

    # Fetch notes for the user
    notes = list(db.notes.find({"username": username}))

    # Fetch contact inquiries made by the user
    contact_messages = list(db.contact.find({"name": username}))

    context = {
        "user": user,
        "tasks": tasks,
        "completed_tasks": completed_tasks,
        "overdue_tasks": overdue_tasks,
        "upcoming_tasks": upcoming_tasks,
        "notes": notes,
        "contact_messages": contact_messages,
    }
    
    return render(request, "admindashboard.html", context)

def logout_user(request):
    # Clear the session and log out the user
    logout(request)
    return redirect('login')

