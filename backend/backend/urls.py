# backend/urls.py (COMPLETE AND CORRECTED)

from django.contrib import admin
from django.urls import path, include
from accounts.views import DoctorListView 

urlpatterns = [
    path('admin/', admin.site.urls),
    
    path('api/auth/', include('accounts.urls')), 
    
    path('api/predictor/', include('predictor.urls')),
    
    path('doctor/<str:speciality>/', DoctorListView.as_view(), name='doctor-list-by-speciality'),
    
    path('doctor/', DoctorListView.as_view(), {'speciality': 'All'}, name='doctor-list-all'),
]