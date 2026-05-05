from django.urls import path
from . import views

urlpatterns = [
    path('reg/', views.reg, name='register'),   
    path('log/', views.log, name='login'),    
    path('volview/', views.volview, name='volview'), 
    path('volunteers/', views.volview),
    path('approve-volunteer/<int:user_id>/', views.approve_volunteer),  
    path('approved_volunteers/', views.approved_volunteers), 
    path('all_users/', views.all_users),
    path('user/<int:id>/delete/', views.delete_user),
    path('user/<int:user_id>/toggle/', views.toggle_user_status),
    path('volunteer/<int:user_id>/delete/', views.delete_volunteer),
    # urls.py
    path('users/search/', views.search_users),
    path('approved_volunteers/search/', views.search_volunteers),
    path('volunteers/search/', views.search_volunteers_all),
    path('requests/', views.all_requests),
path('requests/<int:request_id>/assign/', views.assign_volunteer),
path('requests/<int:request_id>/status/', views.update_request_status),
path('requests/stats/', views.request_stats),
path('reports/create/', views.create_report),
path('reports/', views.get_reports),
path('volunteer/requests/', views.my_requests),
path('volunteer/stats/', views.volunteer_dashboard_stats),
path('profile/<int:user_id>/', views.get_profile),   #vol profile
path('profile/<int:user_id>/update/', views.update_profile, name='update_profile'),
    path('requests/create/', views.create_request),
    path('volunteer/completed-requests/', views.completed_requests),
    path('volunteer/update-status/', views.update_status),
    path('volunteer/<int:volunteer_id>/reports/', views.my_reports, name='my_reports'),
    path('requests/user/<int:user_id>/', views.get_user_requests),
    path('family/add/', views.add_family),
path('family/all/', views.family_users),
path('family/toggle/<int:user_id>/', views.toggle_family_status),
path('family/delete/<int:user_id>/', views.delete_family),
    
]