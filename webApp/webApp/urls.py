
from django.contrib import admin
from django.urls import path
from application import views


urlpatterns = [
    path('admin/', admin.site.urls, name='admin'),
    path('history/', views.history, name='history'),
    path('history/<int:task_id>', views.gotoTask, name='gotoTask'),
    path('', views.index, name='index'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('check_auth/', views.check_auth, name='check_auth'),
    path('main/', views.core_show, name='show_core'),
    path('savefile/', views.savefile, name="savefile"),
    path('deletefiles/', views.deletefiles, name="deletefiles"),
    path('sendmails/', views.sendmails, name="sendmails"),
    path('keycloak_login/', views.keycloak_login, name="keycloak_login"),
    path('login/oauth2/code/keycloak/', views.keycloak_callback, name="keycloak_callback"),
    path('get_task_list/', views.get_task_list, name="get_task_list"),
    path('get_excel_file/', views.get_excel_file, name="get_excel_file"),
]
