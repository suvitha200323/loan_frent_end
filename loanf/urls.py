from django.urls import path,include
from .import views
urlpatterns=[
    path('',views.home,name='home'),
    path('member_list/',views.member_list,name='member_list'),
    path('member_create/',views.member_create,name='member_create'),
    path('member/<int:pk>/delete/',views.member_delete,name='member_delete'),
    path('member/<int:pk>/update/',views.member_update,name='member_update'),
    #--------------loan-------------------
   
    path('loan_list/',views.loan_list,name='loan_list'),
    path('loan_create/',views.loan_create,name='loan_create'),
    path('loan_delete/<int:pk>/',views.loan_delete,name='loan_delete'),
    path('loan_update/<int:pk>/',views.loan_update,name='loan_update'),
    path('loan_schedule/<int:pk>/',views.loan_schedule,name='loan_schedule'),
    #-------------interest  calulation---------
    
    path('interest_list/',views.interest_list,name='interest_list'),
    path('loan_schedule/<int:pk>/download_excel/', views.download_schedule_excel, name='download_schedule_excel'),
    
    
    
]