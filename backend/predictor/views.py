from accounts.models import symptoms_diseases, Predicted_Diseases 
from accounts.serializers import PredictionSerializer
from django.shortcuts import render
import pandas as pd
import numpy as np
from django_pandas.io import read_frame
from imblearn.over_sampling import RandomOverSampler
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
import csv
from django.db import transaction
import os
import pickle
from django.http import JsonResponse
from rest_framework import status 
import difflib
from datetime import datetime 

# --- Global variable for SVM model ---
svm_model = None

# ----------------------------------------------------------------------
# --- Helper Functions (CRITICAL FIX: Removed all scaling) ---
# ----------------------------------------------------------------------
def scale_dataset(dataframe, oversample=False):
    """
    Prepares dataset for training.
    CRITICAL FIX: Removed StandardScaler since features are sparse binary (0s/1s).
    """
    # Separate features (X) and target (y)
    X = dataframe.drop(columns=['prognosis']).values 
    y = dataframe['prognosis'].values
    
    # 🔑 CRITICAL FIX: The following two lines were removed:
    # scaler = StandardScaler()
    # X = scaler.fit_transform(X) 
    
    # X now contains the raw, unscaled 0s and 1s.
    
    # Optional Random Over-Sampling
    if oversample:
        ros = RandomOverSampler()
        X, y = ros.fit_resample(X, y)
        
    data = np.hstack((X, np.reshape(y, (-1, 1))))
    
    return data, X, y 

def get_symptom_map():
    # Construct path to Training.csv
    base_path = os.path.dirname(os.path.realpath(__file__))
    data_file_path = os.path.join(base_path, 'Training.csv')
    
    try:
        df = pd.read_csv(data_file_path)
    except FileNotFoundError:
        print("ERROR: Training.csv not found. Symptom map is empty.")
        return {}, 0 

    field_names = df.columns[:-1].tolist()
    
    symptom_map = {
        name.strip().lower().replace(' ', '_').replace('-', '_'): i 
        for i, name in enumerate(field_names)
    }
    
    return symptom_map, len(field_names)

# --- Global Symptom Map for quick lookup ---
SYMPTOM_TO_INDEX_MAP, EXPECTED_FEATURE_COUNT = get_symptom_map() 


# ----------------------------------------------------------------------
# --- 1. Administrative Views (Data Insert & Training) ---
# ----------------------------------------------------------------------

@api_view(['POST']) 
@permission_classes([IsAdminUser]) 
def insert_patient_data(request):
    """Reads Training.csv, bulk-inserts rows into symptoms_diseases."""
    
    data_file_path = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'Training.csv')
    
    try:
        if symptoms_diseases.objects.exists():
            return Response(
                {"status": "info", "message": "Database already populated. Skipping insertion."},
                status=status.HTTP_200_OK
            )

        with open(data_file_path, 'r') as file:
            reader = csv.reader(file)
            header = next(reader)
            
            field_names = header[:-1] 
            new_symptoms = []

            for row in reader:
                try:
                    symptom_values = [int(value) for value in row[:-1]]
                except ValueError:
                    return Response(
                        {"status": "error", "message": f"Non-integer value found in symptom row: {row[:-1]}"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                    
                prognosis = row[-1]

                field_values = dict(zip(field_names, symptom_values))
                
                new_symptoms.append(symptoms_diseases(
                    prognosis=prognosis, **field_values
                ))

            with transaction.atomic():
                symptoms_diseases.objects.bulk_create(new_symptoms)
                
            return Response(
                {"status": "success", "message": "Database populated successfully!", "rows_inserted": len(new_symptoms)}, 
                status=status.HTTP_201_CREATED
            )

    except FileNotFoundError:
        return Response(
            {"status": "error", "message": f"Training.csv not found at: {data_file_path}"}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    except Exception as e:
        return Response(
            {"status": "error", "message": f"An error occurred during insertion: {str(e)}"}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST']) 
@permission_classes([IsAdminUser]) 
def train(request):
    """Trains SVM model from DB data, saves model.pkl (no scaling)."""
    global svm_model
    
    try:
        base_path = os.path.dirname(os.path.realpath(__file__))
        data_file_path = os.path.join(base_path, 'Training.csv')
        
        try:
            df_header = pd.read_csv(data_file_path).columns.tolist()
            ordered_db_columns = df_header
        except FileNotFoundError:
             return Response(
                {"status": "error", "message": f"Training.csv not found at: {data_file_path}"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        data = pd.DataFrame.from_records(
            symptoms_diseases.objects.all().values()
        ).drop('id', axis=1)
        
        if data.empty:
             return Response(
                {"status": "error", "message": "No data found in the database. Run /insertpd/ first."},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        data = data.reindex(columns=ordered_db_columns)
        data = data.fillna(0) 

        # train_data, X, Y now contains UN-SCALED 0s and 1s
        train_data, X, Y = scale_dataset(data, oversample=True) 
        
        svm_model = SVC(probability=True)
        # Model is now trained on the UN-SCALED binary features, matching prediction input
        svm_model = svm_model.fit(X, Y)
        
        # Define paths
        model_path = os.path.join(base_path, 'model.pkl')
        
        # Save the model
        with open(model_path, 'wb') as f:
            pickle.dump(svm_model, f)
            
        return Response(
            {"status": "success", "message": f"SVM Model trained and saved!", "samples": len(X)}, 
            status=status.HTTP_200_OK
        )

    except Exception as e:
        return Response(
            {"status": "error", "message": f"An error occurred during training: {str(e)}"}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

# ----------------------------------------------------------------------
# --- 2. Prediction View (Uses unscaled input) ---
# ----------------------------------------------------------------------

@api_view(['POST']) 
@permission_classes([IsAuthenticated]) 
def predict(request):
    """
    Loads model, predicts from symptom names, and logs result 
    to the authenticated patient's history.
    """
    
    specialist_map = {
        'Osteoarthristis': 'Rheumatologist', 
        'Arthritis': 'Rheumatologist',
        'Heart attack': 'Cardiologist', 
        'Bronchial Asthma': 'Cardiologist', 
        'Hypertension': 'Cardiologist',
        '(vertigo) Paroymsal  Positional Vertigo': 'ENT_specialist', 
        'Hypothyroidism': 'ENT_specialist',
        'Varicose veins': 'Neurologist', 
        'Paralysis (brain hemorrhage)': 'Neurologist', 
        'Migraine': 'Neurologist', 
        'Cervical spondylosis': 'Neurologist',
        'Allergy': 'Allergist_Immunologist', 
        'Pneumonia': 'Pulmonologist', 
        'AIDS': 'Allergist_Immunologist', 
        'Common Cold': 'General Practitioner', 
        'Tuberculosis': 'Pulmonologist', 
        'Malaria': 'Infectious Disease Specialist', 
        'Dengue': 'Infectious Disease Specialist', 
        'Typhoid': 'Infectious Disease Specialist',
        'Urinary tract infection': 'Urologist', 
        'Dimorphic hemmorhoids(piles)': 'General Surgeon',
        'Acne': 'Dermatologist', 
        'Chicken pox': 'Dermatologist', 
        'Fungal infection': 'Dermatologist', 
        'Psoriasis': 'Dermatologist', 
        'Impetigo': 'Dermatologist',
        'Jaundice': 'Gastroenterologist',
        'Diabetes ': 'Endocrinologist',
        'Gastroenteritis': 'Gastroenterologist',
        'Peptic ulcer diseae': 'Gastroenterologist',
        'GERD': 'Gastroenterologist',
        'Hepatitis A': 'Gastroenterologist',
        'Hepatitis B': 'Gastroenterologist',
        'Hepatitis C': 'Gastroenterologist',
        'Hepatitis D': 'Gastroenterologist',
        'Hepatitis E': 'Gastroenterologist',
        'Alcoholic hepatitis': 'Gastroenterologist',
        'Chronic cholestasis': 'Gastroenterologist',
        'Drug Reaction': 'Dermatologist',
        'Hyperthyroidism': 'Endocrinologist',
        'Gout': 'Rheumatologist',
        'Chikungunya': 'Infectious Disease Specialist',
        'zika': 'Infectious Disease Specialist',
        'Hypoglycemia': 'Endocrinologist',
        'Cushing syndrome': 'Endocrinologist',
        'Liver cirrhosis': 'Gastroenterologist',
    }
    
    symptoms_list = request.data.get('symptoms')

    try:
        patient_profile = request.user.patientprofile 
    except Exception:
        return Response(
            {"status": "error", "message": "Access Denied: Only users with a Patient Profile can use the prediction service."},
            status=status.HTTP_403_FORBIDDEN
        )

    # Validate input type
    if not isinstance(symptoms_list, list):
        return Response(
            {"status": "error", "message": "Input must be a JSON object with a key 'symptoms' containing a list of symptom names."},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Normalize symptoms and detect any unrecognized symptoms early
    cleaned_symptoms = []
    unrecognized = []
    for symptom_name in symptoms_list:
        symptom_name_clean = symptom_name.lower().replace(' ', '_').replace('-', '_')
        if symptom_name_clean in SYMPTOM_TO_INDEX_MAP:
            cleaned_symptoms.append(symptom_name_clean)
        else:
            unrecognized.append(symptom_name)

    if unrecognized:
        # Provide helpful suggestions using difflib
        suggestions = {}
        available_symptoms = list(SYMPTOM_TO_INDEX_MAP.keys())
        for bad in unrecognized:
            bad_clean = bad.lower().replace(' ', '_').replace('-', '_')
            close = difflib.get_close_matches(bad_clean, available_symptoms, n=3, cutoff=0.6)
            # Convert back to user-friendly display (replace underscores)
            suggestions[bad] = [c.replace('_', ' ') for c in close]

        return Response(
            {
                "status": "error",
                "message": "Some symptoms were not recognized.",
                "unrecognized_symptoms": unrecognized,
                "suggestions": suggestions,
                "hint": "Check spelling or use symptom names from the training data (e.g., 'chest_pain')."
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        base_path = os.path.dirname(os.path.realpath(__file__))
        model_path = os.path.join(base_path, 'model.pkl')

        # 1. Load Model
        if not os.path.exists(model_path):
             return Response(
                {"status": "error", "message": "Model file not found. Run /train/ first."},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        with open(model_path, 'rb') as f:
            svm_model = pickle.load(f)

        # 2. Convert symptoms to unscaled input vector (0s and 1s)
        input_vector = np.zeros(EXPECTED_FEATURE_COUNT, dtype=np.int64)

        # Use the previously validated and normalized symptom names
        for symptom_name in cleaned_symptoms:
            index = SYMPTOM_TO_INDEX_MAP[symptom_name]
            input_vector[index] = 1

        # x_final is the UN-SCALED binary input, which now matches the training data format
        x_final = input_vector.reshape(1, -1) 
        
        # 3. Predict and get top 5 results
        _ = svm_model.predict(x_final)
        probas = svm_model.predict_proba(x_final)

        top5_indices = np.argsort(probas, axis=1)[:, -5:]
        top5_values = np.take_along_axis(probas, top5_indices, axis=1)
        top5_labels = svm_model.classes_[top5_indices]

        pd_labels = top5_labels[0][::-1].tolist()
        pd_probas = top5_values[0][::-1].tolist()
        
        predicted_disease = pd_labels[0]
        suggested_specialist = specialist_map.get(predicted_disease, "General Practitioner")
        
        # --- 4. FETCH DOCTOR INFORMATION FOR EACH PREDICTION ---
        from accounts.models import Doctor
        from accounts.serializers import DoctorSerializer
        
        top_predictions = []
        for label, prob in zip(pd_labels, pd_probas):
            specialist_type = specialist_map.get(label, "General Practitioner")
            
            # Query for an available doctor matching this specialization
            doctor = Doctor.objects.filter(
                specialization=specialist_type,
                is_available=True
            ).order_by('-experience_years').first()
            
            # Build prediction object with nested doctor details
            prediction_obj = {
                "disease": label,
                "probability": f"{prob:.4f}",
                "specialist_type": specialist_type,
                "doctor": None
            }
            
            # If doctor found, serialize and include their details
            if doctor:
                doctor_serializer = DoctorSerializer(doctor)
                prediction_obj["doctor"] = doctor_serializer.data
            
            top_predictions.append(prediction_obj)

        # --- 5. LOG THE PREDICTION TO PATIENT PROFILE ---
        log_entry_str = (
            f"{datetime.now().strftime('%Y-%m-%d %H:%M')}: "
            f"Predicted: {predicted_disease} "
            f"(Specialist: {suggested_specialist}). "
            f"Symptoms: {', '.join(symptoms_list)}"
        )
        
        patient_profile.medical_history.append(log_entry_str)
        patient_profile.save()
        
        # --- 6. Return the result with nested doctor information ---
        return Response({
            "status": "success",
            "message": "Prediction made and logged successfully to your history.",
            "predicted_disease": predicted_disease,
            "suggested_specialist": suggested_specialist,
            "top_5_predictions": top_predictions
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {"status": "error", "message": f"An error occurred during prediction: {str(e)}"}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )