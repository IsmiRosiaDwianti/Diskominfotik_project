from django.urls import path
from .views import (
    DashboardView,
    ServiceListView,
    ServiceCreateView,
    ServiceUpdateView,
    ServiceDeleteView,
    ContactListView,
    ContactCreateView,
    ContactUpdateView,   
    ContactDeleteView,   
    PowerView,
    power_data
)

urlpatterns = [

    # ======================
    # DASHBOARD
    # ======================
    path('', DashboardView.as_view(), name='dashboard'),
    path('dashboard/', DashboardView.as_view(), name='dashboard_alt'),

    # ======================
    # SERVICES
    # ======================
    path('services/', ServiceListView.as_view(), name='service_list'),
    path('services/add/', ServiceCreateView.as_view(), name='service_create'),

    # EDIT SERVICE
    path('services/edit/<int:pk>/', ServiceUpdateView.as_view(), name='service_update'),

    # DELETE SERVICE 
    path('services/delete/<int:pk>/', ServiceDeleteView.as_view(), name='service_delete'),

    # ======================
    # CONTACTS
    # ======================
    path('contacts/', ContactListView.as_view(), name='contact_list'),
    path('contacts/add/', ContactCreateView.as_view(), name='contact_create'),

    # EDIT CONTACT
    path('contacts/edit/<int:pk>/', ContactUpdateView.as_view(), name='contact_update'),

   #Delete Contact
    path('contacts/delete/<int:pk>/', ContactDeleteView.as_view(), name='contact_delete'),

    # ======================
    # POWER
    # ======================
    path('power/', PowerView.as_view(), name='power'),

    # ======================
    # API (UNTUK GRAFIK)
    # ======================
    path('api/power-data/', power_data, name='power_data'),
]