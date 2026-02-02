from django.shortcuts import render, redirect
from pymongo import MongoClient
from datetime import datetime, date
from bson.objectid import ObjectId
import uuid
from django.http import JsonResponse
from django.http import JsonResponse


# MongoDB connection setup
client = MongoClient('mongodb://localhost:27017/')
db = client['INFS740_TaskManagement']
tasks_collection = db['tasks']
notes_collection = db["notes"] 


# Landing Page
def userhome(request):
    now = datetime.now()
    today = now.date()  # Get the current date without time
    username = request.session.get("username")
    # Task Summary
    tasks = list(db.tasks.find({"username": username}))
    
    past_tasks_count = 0
    present_tasks_count = 0
    upcoming_tasks_count = 0
    notifications = []
    
    for task in tasks:
        deadline = task.get("deadline")
        if deadline:
            deadline_date = datetime.strptime(deadline, "%Y-%m-%d").date()  # Ensure only the date part is used
            
            # Categorize tasks
            if deadline_date < today:  # Tasks with deadlines before today are past tasks
                past_tasks_count += 1
                if not task.get("completed"):
                    notifications.append({
                        "title": "Task Overdue",
                        "time": now,
                        "description": f"Task '{task['title']}' was due on {task['deadline']}."
                    })
            elif deadline_date == today:  # Tasks with today's deadline are present tasks
                present_tasks_count += 1
                notifications.append({
                    "title": "Task Due Today",
                    "time": now,
                    "description": f"Task '{task['title']}' is due today."
                })
            else:  # Tasks with deadlines after today are upcoming tasks
                upcoming_tasks_count += 1
                if (deadline_date - today).days == 1:  # Due tomorrow
                    notifications.append({
                        "title": "Task Due Soon",
                        "time": now,
                        "description": f"Task '{task['title']}' is due on {task['deadline']}."
                    })
            
            # Completed task notification
            if task.get("completed"):
                notifications.append({
                    "title": "Task Completed",
                    "time": task.get("completed_at", now),
                    "description": f"Task '{task['title']}' has been marked as completed."
                })
    
    # Sort notifications by time
    notifications = sorted(notifications, key=lambda x: x['time'], reverse=True)
    
    # Pass data to the template
    context = {
        'past_tasks_count': past_tasks_count,
        'present_tasks_count': present_tasks_count,
        'upcoming_tasks_count': upcoming_tasks_count,
        'notifications_preview': notifications[:3],  # Show top 3 notifications for preview
    }
    
    return render(request, 'userhome.html', context)


# Add Task Page
def add_task_page(request):
    return render(request, 'addtask.html')


# Add Task to DB
def add_task(request):
    if request.method == "POST":
        task_title = request.POST.get("task-title")
        task_deadline = request.POST.get("task-deadline")
        task_priority = request.POST.get("task-priority")
        username = request.session.get("username") or request.GET.get("username")
        print(task_title)
        print(task_priority)
        print(task_deadline)
        # Insert task into MongoDB
        task_data = {
            "title": task_title,
            "deadline": task_deadline,
            "priority": task_priority,
            "username": username,
        }
        tasks_collection.insert_one(task_data)

        # Display success message
        #messages.success(request, "Task added successfully!")
        return redirect('viewtasks')  # Redirect back to Add Task page

    return render(request, "addtask.html")


def update_task_page(request):
    # Fetch tasks from MongoDB
    username = request.session.get("username")
    tasks = db.tasks.find({"username": username})  # Assuming your collection is `tasks`
    return render(request, 'update-task.html', {'tasks': tasks})


# Update Task in DB
def update_task_to_db(request):
    if request.method == 'POST':
        task_title = request.POST.get('task_title')  # Using title as the key
        updated_title = request.POST.get('title')
        updated_deadline = request.POST.get('deadline')

        # Update the task in MongoDB
        db.tasks.update_one(
            {'title': task_title},  # Match task by title
            {'$set': {'title': updated_title, 'deadline': updated_deadline}}
        )
        return redirect('viewtasks')  # Redirect to view tasks page
    return redirect('update_task_page')


def view_tasks(request):
    username = request.session.get("username")  # Get the username from the request query parameters
    tasks = list(db.tasks.find({"username": username}))
    #tasks = list(db.tasks.find())  # Fetch all tasks from MongoDB

    # Categorize tasks based on deadlines
    past_tasks = []
    present_tasks = []
    upcoming_tasks = []
    today = datetime.now().date()

    for task in tasks:
        task_deadline = datetime.strptime(task.get('deadline', ''), '%Y-%m-%d').date() if task.get('deadline') else None
        if task_deadline:
            if task_deadline < today:
                past_tasks.append(task)
            elif task_deadline == today:
                present_tasks.append(task)
            else:
                upcoming_tasks.append(task)

    context = {
        'past_tasks': past_tasks,
        'present_tasks': present_tasks,
        'upcoming_tasks': upcoming_tasks,
    }
    return render(request, 'view-tasks.html', context)

# Delete Task
def delete_task(request, task_title):
    if request.method == "POST":
        # Remove task by title
        db.tasks.delete_one({'title': task_title})
        return redirect('viewtasks')  # Redirect back to view tasks


# View for Notifications
def notifications(request):
    now = datetime.now()
    notifications = []
    username = request.session.get("username")

    # Fetch tasks from MongoDB
    tasks = list(db.tasks.find({"username": username}))

    for task in tasks:
        deadline = task.get("deadline")
        if deadline:
            deadline_date = datetime.strptime(deadline, "%Y-%m-%d")
            
            # 1. Task Assignment Notification
            if task.get("assigned_to") == request.user.username:
                notifications.append({
                    "title": f"Task Assigned: {task['title']}",
                    "time": task.get("created_at", now),
                    "description": f"Task '{task['title']}' has been assigned to you."
                })
            
            # 2. Upcoming Deadline Notification
            if 0 <= (deadline_date - now).days <= 1:  # Deadline within the next day
                notifications.append({
                    "title": "Task Due Soon",
                    "time": now,
                    "description": f"Task '{task['title']}' is due on {task['deadline']}."
                })
            
            # 3. Overdue Task Notification
            if deadline_date < now and not task.get("completed"):
                notifications.append({
                    "title": "Task Overdue",
                    "time": now,
                    "description": f"Task '{task['title']}' was due on {task['deadline']}."
                })
            
            # 4. Completed Task Notification
            if task.get("completed"):
                notifications.append({
                    "title": "Task Completed",
                    "time": task.get("completed_at", now),
                    "description": f"Task '{task['title']}' has been marked as completed."
                })

    # Sort notifications by most recent
    notifications = sorted(notifications, key=lambda x: x['time'], reverse=True)

    return render(request, 'notifications.html', {'notifications': notifications})


# Notebook Page
def notebook(request):
	username = request.session.get("username")
	notes = list(db.notes.find({"username": username}))
	for note in notes:
		note['id'] = str(note.pop('_id')) 
	return render(request, 'notebook.html', {'notes': notes})


# Add Note Page
def add_note_page(request):
    return render(request, 'add-note.html')


# Add Note to DB
def add_note_to_db(request):
    if request.method == 'POST':
        note_title = request.POST.get('note_title')
        note_content = request.POST.get('note_content')
        username = request.session.get("username") or request.GET.get("username")
        # Generate a UUID for the primary key
        note_id = str(uuid.uuid4())

        db.notes.insert_one({
            'id': note_id,  # Custom primary key
            'title': note_title,
            'content': note_content,
            'username':username,
        })
        return redirect('notebook')
    return redirect('add_note_page')


def delete_note(request, note_id):
    if request.method == 'DELETE':
        try:
            # Convert note_id to ObjectId
            result = db.notes.delete_one({'_id': ObjectId(note_id)})
            if result.deleted_count > 0:
                return JsonResponse({'message': 'Note deleted successfully'}, status=200)
            else:
                return JsonResponse({'message': 'Note not found'}, status=404)
        except Exception as e:
            return JsonResponse({'message': f'Error: {str(e)}'}, status=500)
    return JsonResponse({'message': 'Invalid request'}, status=400)