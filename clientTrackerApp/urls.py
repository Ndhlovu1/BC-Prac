from django.urls import path
from . import views
from .forms import *
from django.contrib.auth import views as auth_views

urlpatterns = [



    path("login/",  auth_views.LoginView.as_view(template_name="auth/login.html",
                                                 authentication_form=StaffLoginForm,redirect_authenticated_user=True,), name="staff-login"),

    path("logout/", auth_views.LogoutView.as_view(next_page="staff-login"), name="staff-logout"),

    # Clients
    path("", views.client_list, name="client-list"),
    path("clients/new/", views.client_create, name="client-create"),
    path("clients/<int:pk>/", views.client_detail, name="client-detail"),
    path("clients/<int:pk>/edit/", views.client_edit, name="client-edit"),
    path("clients/<int:pk>/delete/", views.client_delete, name="client-delete"),

    # Contacts
    path("clients/<int:client_pk>/contacts/new/", views.contact_create, name="contact-create-for-client"),
    path("contacts/new/", views.contact_create, name="contact-create"),
    path("contacts/<int:pk>/edit/", views.contact_edit, name="contact-edit"),
    path("contacts/<int:pk>/delete/", views.contact_delete, name="contact-delete"),

    # Delinking and Linking Contacts
    path("contacts/<int:pk>/delink/", views.contact_delink, name="contact-delink"),
    path("contacts/delinked/",      views.delinked_contacts, name="delinked-contacts"),
    path("contacts/<int:pk>/relink/", views.contact_relink, name="contact-relink"),

 # Delinking/Soft-Delete and Restoring Clients
    path("clients/<int:pk>/delink/", views.client_delink,   name="client-delink"),
    path("clients/delinked/",       views.delinked_clients, name="delinked-clients"),
    path("clients/<int:pk>/relink/", views.client_relink,   name="client-relink"),

    # Downloading PDF of Contacts
    path("contacts/pdf/", views.contacts_pdf, name="contacts-pdf"),
    path("clients/<int:pk>/contacts/pdf/", views.client_contacts_pdf, name="client-contacts-pdf"),
    
]