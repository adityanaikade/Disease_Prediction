from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate, login, logout
from .serializers import (
    UserRegistrationSerializer, 
    PatientProfileSerializer, 
    DoctorProfileSerializer,
    PublicDoctorProfileSerializer 
)
from .models import AppUser, PatientProfile, DoctorProfile
from django.shortcuts import get_object_or_404 

class RegisterView(generics.CreateAPIView):
    """Handles user registration and creates the appropriate Patient or Doctor profile."""
    queryset = AppUser.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = UserRegistrationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        role = serializer.validated_data.pop('role')
        user = serializer.save() 

        if role == 'patient':
            PatientProfile.objects.create(user=user, 
                                          first_name=user.username, 
                                          last_name='') 
        elif role == 'doctor':
            DoctorProfile.objects.create(user=user, name=user.username)
        
        return Response({'message': 'User registered successfully', 'role': role}, 
                        status=status.HTTP_201_CREATED)

class LoginView(APIView):
    """Authenticates user and initiates session login."""
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        # NOTE: Django's authenticate method should not require the 'request' parameter 
        # unless you are using specific authentication backends. 
        user = authenticate(email=email, password=password) 
        
        if user is not None:
            login(request, user)
            # Determine the user's role
            role = 'patient' if hasattr(user, 'patientprofile') else 'doctor'
            
            # Get new_patient flag from patient profile if patient
            new_patient = False
            if role == 'patient':
                new_patient = user.patientprofile.new_patient
            
            return Response({
                'detail': 'Login successful', 
                'role': role, 
                'username': user.username,
                'new_patient': new_patient
            }, status=status.HTTP_200_OK)
        else:
            return Response({'detail': 'Invalid Credentials'}, status=status.HTTP_400_BAD_REQUEST)

class LogoutView(APIView):
    """Logs out the user by terminating the session."""
    permission_classes = (permissions.IsAuthenticated,)
    
    def post(self, request):
        logout(request)
        return Response({'detail': 'Successfully logged out'}, status=status.HTTP_200_OK)


# --- Profile Views (Authenticated Users) ---

class PatientProfileView(generics.RetrieveUpdateAPIView):
    """Allows authenticated patients to view and update their profile."""
    serializer_class = PatientProfileSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        # Enforce that only PatientProfile owners can access this view
        if not hasattr(self.request.user, 'patientprofile'):
             # Raise a 403 Forbidden if the user is not a patient
            raise permissions.PermissionDenied("Access denied. User is not a patient.")

        # Fetch the profile linked to the currently logged-in user
        return self.request.user.patientprofile

class DoctorProfileView(generics.RetrieveUpdateAPIView):
    """Allows authenticated doctors to view and update their profile."""
    serializer_class = DoctorProfileSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
         # Enforce that only DoctorProfile owners can access this view
        if not hasattr(self.request.user, 'doctorprofile'):
             # Raise a 403 Forbidden if the user is not a doctor
            raise permissions.PermissionDenied("Access denied. User is not a doctor.")

        return self.request.user.doctorprofile


# --- Doctor Search View (Publicly Accessible) ---

class DoctorListView(APIView):
    """
    Publicly accessible view to list and search doctors by speciality.
    The permission is AllowAny (default if not set, but good to be explicit).
    """
    permission_classes = (permissions.AllowAny,) # 🔑 Important: Allow access without login

    def get(self, request, speciality='All'):
        if speciality == 'All':
            # Retrieve all doctors
            doctors = DoctorProfile.objects.all()
        else:
            # Filter doctors by the provided speciality (case-insensitive)
            doctors = DoctorProfile.objects.filter(speciality__iexact=speciality)

        # 🔑 Use the PublicDoctorProfileSerializer
        serializer = PublicDoctorProfileSerializer(doctors, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)