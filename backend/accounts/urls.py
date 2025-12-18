# accounts/urls.py
from django.urls import path
from .views import RegisterView, LoginView, LogoutView, PatientProfileView, DoctorProfileView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='auth_register'),
    path('login/', LoginView.as_view(), name='auth_login'),
    path('logout/', LogoutView.as_view(), name='auth_logout'),
    path('profile/patient/', PatientProfileView.as_view(), name='patient_profile'),
    path('profile/doctor/', DoctorProfileView.as_view(), name='doctor_profile'), 
]