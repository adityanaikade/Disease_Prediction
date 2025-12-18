from django.core.management.base import BaseCommand
from accounts.models import Doctor

class Command(BaseCommand):
    help = 'Populate sample doctors for each specialization'

    def handle(self, *args, **options):
        doctors_data = [
            # Cardiologists
            {'name': 'Dr. Rajesh Kumar', 'specialization': 'Cardiologist', 'contact_number': '+91-9876543210', 'email': 'rajesh.cardio@hospital.com', 'clinic_address': 'Apollo Hospital, Mumbai', 'experience_years': 15, 'is_available': True},
            {'name': 'Dr. Priya Sharma', 'specialization': 'Cardiologist', 'contact_number': '+91-9876543211', 'email': 'priya.heart@hospital.com', 'clinic_address': 'Max Healthcare, Delhi', 'experience_years': 12, 'is_available': True},
            
            # Rheumatologists
            {'name': 'Dr. Vikram Singh', 'specialization': 'Rheumatologist', 'contact_number': '+91-9876543212', 'email': 'vikram.rheum@hospital.com', 'clinic_address': 'Fortis Hospital, Bangalore', 'experience_years': 18, 'is_available': True},
            {'name': 'Dr. Anjali Gupta', 'specialization': 'Rheumatologist', 'contact_number': '+91-9876543213', 'email': 'anjali.joint@hospital.com', 'clinic_address': 'Manipal Hospital, Pune', 'experience_years': 10, 'is_available': True},
            
            # ENT Specialists
            {'name': 'Dr. Arun Patel', 'specialization': 'ENT_specialist', 'contact_number': '+91-9876543214', 'email': 'arun.ent@hospital.com', 'clinic_address': 'Sterling Hospital, Ahmedabad', 'experience_years': 14, 'is_available': True},
            {'name': 'Dr. Neha Verma', 'specialization': 'ENT_specialist', 'contact_number': '+91-9876543215', 'email': 'neha.throat@hospital.com', 'clinic_address': 'Medanta Hospital, Gurgaon', 'experience_years': 11, 'is_available': True},
            
            # Neurologists
            {'name': 'Dr. Suresh Menon', 'specialization': 'Neurologist', 'contact_number': '+91-9876543216', 'email': 'suresh.neuro@hospital.com', 'clinic_address': 'Columbia Asia, Bangalore', 'experience_years': 16, 'is_available': True},
            {'name': 'Dr. Deepika Das', 'specialization': 'Neurologist', 'contact_number': '+91-9876543217', 'email': 'deepika.brain@hospital.com', 'clinic_address': 'Lilavati Hospital, Mumbai', 'experience_years': 13, 'is_available': True},
            
            # Allergist/Immunologist
            {'name': 'Dr. Rohan Shah', 'specialization': 'Allergist_Immunologist', 'contact_number': '+91-9876543218', 'email': 'rohan.allergy@hospital.com', 'clinic_address': 'Breach Candy Hospital, Mumbai', 'experience_years': 12, 'is_available': True},
            {'name': 'Dr. Meera Iyer', 'specialization': 'Allergist_Immunologist', 'contact_number': '+91-9876543219', 'email': 'meera.immune@hospital.com', 'clinic_address': 'Kauvery Hospital, Chennai', 'experience_years': 9, 'is_available': True},
            
            # Pulmonologists
            {'name': 'Dr. Arjun Nair', 'specialization': 'Pulmonologist', 'contact_number': '+91-9876543220', 'email': 'arjun.lung@hospital.com', 'clinic_address': 'Hinduja Hospital, Mumbai', 'experience_years': 17, 'is_available': True},
            {'name': 'Dr. Shalini Sinha', 'specialization': 'Pulmonologist', 'contact_number': '+91-9876543221', 'email': 'shalini.respiratory@hospital.com', 'clinic_address': 'Nanavati Hospital, Mumbai', 'experience_years': 11, 'is_available': True},
            
            # Infectious Disease Specialists
            {'name': 'Dr. Mohit Joshi', 'specialization': 'Infectious Disease Specialist', 'contact_number': '+91-9876543222', 'email': 'mohit.infection@hospital.com', 'clinic_address': 'St. Luke\'s Hospital, Mumbai', 'experience_years': 15, 'is_available': True},
            {'name': 'Dr. Simran Kapoor', 'specialization': 'Infectious Disease Specialist', 'contact_number': '+91-9876543223', 'email': 'simran.disease@hospital.com', 'clinic_address': 'Bhaktivedanta Hospital, Mumbai', 'experience_years': 10, 'is_available': True},
            
            # Urologists
            {'name': 'Dr. Varun Malhotra', 'specialization': 'Urologist', 'contact_number': '+91-9876543224', 'email': 'varun.urology@hospital.com', 'clinic_address': 'Bhatia Hospital, Mumbai', 'experience_years': 14, 'is_available': True},
            {'name': 'Dr. Kavya Reddy', 'specialization': 'Urologist', 'contact_number': '+91-9876543225', 'email': 'kavya.kidney@hospital.com', 'clinic_address': 'Apollo Hospitals, Chennai', 'experience_years': 12, 'is_available': True},
            
            # General Surgeons
            {'name': 'Dr. Sanjay Saxena', 'specialization': 'General Surgeon', 'contact_number': '+91-9876543226', 'email': 'sanjay.surgery@hospital.com', 'clinic_address': 'Aster DM Healthcare, Bangalore', 'experience_years': 19, 'is_available': True},
            {'name': 'Dr. Pooja Nambiar', 'specialization': 'General Surgeon', 'contact_number': '+91-9876543227', 'email': 'pooja.surgical@hospital.com', 'clinic_address': 'Max Hospital, Mumbai', 'experience_years': 13, 'is_available': True},
            
            # Dermatologists
            {'name': 'Dr. Nikhil Kapoor', 'specialization': 'Dermatologist', 'contact_number': '+91-9876543228', 'email': 'nikhil.skin@hospital.com', 'clinic_address': 'Skin Specialty Clinic, Delhi', 'experience_years': 11, 'is_available': True},
            {'name': 'Dr. Anjana Singh', 'specialization': 'Dermatologist', 'contact_number': '+91-9876543229', 'email': 'anjana.derma@hospital.com', 'clinic_address': 'Dermatology Care Center, Bangalore', 'experience_years': 10, 'is_available': True},
            
            # Endocrinologists
            {'name': 'Dr. Ramesh Tyagi', 'specialization': 'Endocrinologist', 'contact_number': '+91-9876543230', 'email': 'ramesh.endo@hospital.com', 'clinic_address': 'Diabetes Care Clinic, Delhi', 'experience_years': 16, 'is_available': True},
            {'name': 'Dr. Ritu Agarwal', 'specialization': 'Endocrinologist', 'contact_number': '+91-9876543231', 'email': 'ritu.hormone@hospital.com', 'clinic_address': 'Endocrinology Center, Mumbai', 'experience_years': 12, 'is_available': True},
            
            # Gastroenterologists
            {'name': 'Dr. Ashok Mishra', 'specialization': 'Gastroenterologist', 'contact_number': '+91-9876543232', 'email': 'ashok.gastro@hospital.com', 'clinic_address': 'GI Health Center, Mumbai', 'experience_years': 18, 'is_available': True},
            {'name': 'Dr. Vandana Khanna', 'specialization': 'Gastroenterologist', 'contact_number': '+91-9876543233', 'email': 'vandana.digest@hospital.com', 'clinic_address': 'Gastro Care Clinic, Pune', 'experience_years': 14, 'is_available': True},
            
            # General Practitioners
            {'name': 'Dr. Sunil Kumar', 'specialization': 'General Practitioner', 'contact_number': '+91-9876543234', 'email': 'sunil.gp@hospital.com', 'clinic_address': 'Primary Care Clinic, Mumbai', 'experience_years': 20, 'is_available': True},
            {'name': 'Dr. Rani Desai', 'specialization': 'General Practitioner', 'contact_number': '+91-9876543235', 'email': 'rani.gp@hospital.com', 'clinic_address': 'Community Health Center, Delhi', 'experience_years': 15, 'is_available': True},
        ]

        created_count = 0
        for doctor_data in doctors_data:
            doctor, created = Doctor.objects.get_or_create(
                email=doctor_data['email'],
                defaults=doctor_data
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'Created doctor: {doctor.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Doctor already exists: {doctor.name}'))

        self.stdout.write(self.style.SUCCESS(f'\nTotal doctors created: {created_count}'))
