from django.urls import path,include
from . import views

urlpatterns = [
    path('userhome', views.userhome, name='userhome'),  # Landing page
    path('addtask/', views.add_task_page, name='addtask'),  # Load Add Task Page
    path('addtaskdb/', views.add_task, name='addtaskdb'),  # Add Task to DB
      path('updatetask/', views.update_task_page, name='updatetask'),
    path('update_task_to_db/', views.update_task_to_db, name='update_task_to_db'),
    path('viewtasks/', views.view_tasks, name='viewtasks'),  # View All Tasks
    path('delete_task/<str:task_title>/', views.delete_task, name='delete_task'),
    path('notifications/', views.notifications, name='notifications'),  # Notifications
    path('notebook/', views.notebook, name='notebook'),  # Notebook
    path('addnote/', views.add_note_page, name='addnote'),  # Load Add Note Page
    path('addnotedb/', views.add_note_to_db, name='addnotedb'),  # Add Note to DB
    path('deletenote/<str:note_id>/', views.delete_note, name='deletenote'),



]
