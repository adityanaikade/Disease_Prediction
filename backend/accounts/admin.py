from django.contrib import admin
from .models import AppUser, PatientProfile, DoctorProfile, Doctor, symptoms_diseases, Predicted_Diseases

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'specialization', 'experience_years', 'is_available', 'contact_number')
    list_filter = ('specialization', 'is_available', 'experience_years')
    search_fields = ('name', 'email', 'contact_number')
    ordering = ('-experience_years', 'name')
    fields = ('name', 'specialization', 'contact_number', 'email', 'clinic_address', 'experience_years', 'is_available')

admin.site.register(AppUser)
admin.site.register(PatientProfile)
admin.site.register(DoctorProfile)
admin.site.register(symptoms_diseases)
admin.site.register(Predicted_Diseases)
