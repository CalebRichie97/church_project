from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about.html, name='about'),
    path('gallery/', views.gallery, name='gallery'),
    path('events/', views.events, name='events'),
    path('members/',views.members,name='members'),
    path('members/edit/<int:member_id>/',views.edit_member,name='edit_member'),
    path('members/delete/<int:member_id>/', views.delete_member, name='delete_member'),
    path('members/export/', views.export_members, name='export_members'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup, name='signup'),
    path('events/manage/', views.events_manage, name='events_manage'),
    path('events/edit/<int:event_id>/', views.edit_event, name='edit_event'), 
    path('events/delete/<int:event_id>/', views.delete_event, name='delete_event'),
]