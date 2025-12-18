# predictor/urls.py

from django.urls import path
from .views import predict, insert_patient_data, train 

urlpatterns = [
    # Prediction: Now accepts POST request with JSON body (symptom names)
    # The URL no longer needs the <str:symptoms> parameter in the path.
    path('prediction/', predict, name='predict'), 
    
    # Data Insertion (Still POST)
    path('insertpd/', insert_patient_data, name='insertpd'), 
    
    # Training (Still POST)
    path('train/', train, name='train'),
]