from rest_framework import serializers
from django.contrib.auth import authenticate, get_user_model
from .models import PatientProfile, DoctorProfile, Predicted_Diseases

User = get_user_model() 



class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Handles AppUser registration, validating password and capturing the user's role.
    """
    password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=['patient', 'doctor'], write_only=True) 

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'role']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        role = validated_data.pop('role', None) 
        
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password']
        )
        user.username = validated_data.get('username')
        user.save()
        
        # Profile creation is handled in the View.
        return user


# ====================================================================
# 2. Login Serializer
# ====================================================================

class LoginSerializer(serializers.Serializer):
    """
    Handles user login using email and password, and returns the user's role.
    """
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    user = serializers.SerializerMethodField(read_only=True)
    role = serializers.SerializerMethodField(read_only=True)

    def get_user(self, obj):
        return obj.get('user').username

    def get_role(self, obj):
        user = obj.get('user')
        if hasattr(user, 'patientprofile'):
            return 'patient'
        elif hasattr(user, 'doctorprofile'):
            return 'doctor'
        return None

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        # Use Django's authenticate
        user = authenticate(email=email, password=password)
        
        if not user:
            raise serializers.ValidationError("Invalid email or password")
            
        data['user'] = user
        return data


# ====================================================================
# 3. Patient Profile Serializer
# ====================================================================

class PatientProfileSerializer(serializers.ModelSerializer):
    """Serializer for retrieving and updating PatientProfile data."""
    email = serializers.ReadOnlyField(source='user.email') 
    username = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = PatientProfile
        fields = [
            'id', 'email', 'username', 'age', 'sex', 'first_name', 'last_name', 
            'medical_history', 'dob_day', 'dob_month', 'dob_year', 
            'height', 'weight', 'current_med', 'exercise', 'diet', 
            'smoke_cons', 'alcohol_cons', 'bp_log', 'blood_glucose', 'new_patient'
        ]
        read_only_fields = ('medical_history', 'bp_log', 'blood_glucose')


# ====================================================================
# 4. Doctor Profile Serializer (For logged-in doctor to edit their profile)
# ====================================================================

class DoctorProfileSerializer(serializers.ModelSerializer):
    """Serializer for retrieving and updating DoctorProfile data."""
    email = serializers.ReadOnlyField(source='user.email')
    username = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = DoctorProfile
        fields = [
            'user_id', 'email', 'username', 'name', 'speciality', 'sex', 
            'experience', 'work_address', 'mobile_no', 'image_link', 'profile_link'
        ]
        # 'user_id' is the primary key and links to the AppUser


# ====================================================================
# 5. Public Doctor Profile Serializer (For doctor search/contact page)
# 🔑 THIS IS THE NEW SERIALIZER FOR THE CONTACT DOCTOR FEATURE
# ====================================================================

class PublicDoctorProfileSerializer(serializers.ModelSerializer):
    """
    Serializer to display public details of doctors for the search listing.
    """
    # Pull user details from the linked AppUser
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = DoctorProfile
        fields = [
            'username', 
            'email', 
            'name', 
            'speciality', 
            'experience', 
            'work_address', 
            'mobile_no', 
            'image_link'
        ]
        # All fields are read-only for public consumption
        read_only_fields = fields 


# ====================================================================
# 6. Doctor Serializer (for nested predictions response)
# ====================================================================

from .models import Doctor

class DoctorSerializer(serializers.ModelSerializer):
    """
    Serializer for the Doctor model - returns contact details for specialist lookup.
    """
    class Meta:
        model = Doctor
        fields = ('doctor_id', 'name', 'specialization', 'contact_number', 'email', 
                  'clinic_address', 'experience_years', 'is_available')
        read_only_fields = fields


# ====================================================================
# 7. Prediction Serializer (for logging prediction results)
# ====================================================================

# NOTE: This serializer typically belongs in your 'predictor' app's serializers.py
# If you are using it in the 'predictor' app, remove it from here.

class PredictionSerializer(serializers.ModelSerializer):
    """
    Serializer for the Predicted_Diseases model. 
    """
    class Meta:
        model = Predicted_Diseases
        fields = ('diseases', 'diseases_prob', 'consult_doctor')