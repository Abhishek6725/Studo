from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Student URLs
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.student_create, name='student_create'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
    path('students/<int:pk>/edit/', views.student_edit, name='student_edit'),
    
    # Academic Records
    path('students/<int:student_pk>/academic-records/add/', views.academic_record_create, name='academic_record_create'),
    
    # Behavior Records
    path('students/<int:student_pk>/behavior-records/add/', views.behavior_record_create, name='behavior_record_create'),
    
    # Report Cards
    path('students/<int:student_pk>/report-card/term/<int:term>/year/<int:year>/', 
         views.generate_report_card, name='generate_report_card'),
    path('report-cards/', views.report_card_list, name='report_card_list'),
    
    # Analytics
    path('analytics/', views.analytics_dashboard, name='analytics'),
    
    # Bulk Operations
    path('bulk-operations/', views.bulk_operations, name='bulk_operations'),
]