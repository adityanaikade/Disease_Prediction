# Copilot Instructions for Disease Prediction AI System

## Project Overview

**PrakritiAI** is a full-stack disease prediction system combining Django REST backend with React frontend. It predicts diseases from symptoms using a trained SVM classifier and connects patients with appropriate medical specialists.

### Stack
- **Backend**: Django + Django REST Framework with PostgreSQL (port 8000)
- **Frontend**: React 19 with Material-UI + styled-components (port 3000)
- **ML**: Scikit-learn SVM (no scaling — binary symptom features preserved)
- **Auth**: Django Session + CSRF tokens

---

## Critical Architecture & Data Flows

### 1. **Authentication Pattern**

Users register as either `patient` or `doctor`. The system enforces role-based access:

```python
# Role determined by profile existence (OneToOne relationships):
# - PatientProfile → patient role
# - DoctorProfile → doctor role

# In views: hasattr(user, 'patientprofile') determines role
# Frontend: useAuth() hook reads from session, ProtectedRoute enforces via allowedRoles
```

**Key integration points:**
- `accounts/views.py`: RegisterView creates user + appropriate profile in one transaction
- `frontend/context/AuthContext.js`: Manages user state, provides `useAuthAxios()` with CSRF handling
- CSRF token auto-extracted from cookies; required for all mutating requests

### 2. **API Endpoints Structure**

```
/api/auth/ → accounts/urls.py
  POST /register/       → Creates user + profile
  POST /login/          → Returns {detail, role, username}
  POST /logout/         → Clears session
  GET/PUT /profile/patient/  → Retrieve/update patient data
  GET/PUT /profile/doctor/   → Retrieve/update doctor data

/api/predictor/ → predictor/urls.py
  POST /prediction/     → Requires symptom list, returns top-5 predictions
  POST /insertpd/       → Admin only: bulk load Training.csv → symptoms_diseases
  POST /train/          → Admin only: trains SVM, saves model.pkl

/doctor/<speciality>/ → DoctorListView (public)
  GET /doctor/Cardiologist  → Returns matching doctors
```

### 3. **ML Pipeline (predictor/views.py)**

**Critical constraint: No scaling applied to features.**

- **Training** (`train()` function):
  1. Loads Training.csv → symptom features are 0/1 binary
  2. RandomOverSampler if imbalanced data
  3. ~~StandardScaler removed~~ (features are sparse binary; scaling breaks interpretability)
  4. Saves SVM model + training metadata to `model.pkl`

- **Prediction** (`predict()` function):
  1. Client sends `{"symptoms": ["symptom1", "symptom2", ...]}`
  2. Builds binary input vector from SYMPTOM_TO_INDEX_MAP (dynamically loaded from CSV columns)
  3. Returns top-5 diseases + probabilities + suggested specialist
  4. **Logs prediction to patient's medical_history (ArrayField)** with timestamp

- **Specialist Mapping**:
  Dictionary hardcoded in `predict()` maps disease → specialist type (e.g., "Heart attack" → "Cardiologist"). Used for care routing.

---

## Project-Specific Patterns & Conventions

### **Django Models**

1. **AppUser** (custom):
   - `USERNAME_FIELD = 'email'` (email is auth identifier)
   - OneToOne relations to PatientProfile or DoctorProfile
   - `AppUserManager.create_user()` handles creation; profiles created in views, not manager

2. **PatientProfile**:
   - `medical_history`: ArrayField (Postgres) stores timestamped prediction logs
   - `bp_log`, `blood_glucose`: JSONField for time-series vitals
   - Default values for most fields (name defaults to 'a', sex to 'Not to say')

3. **DoctorProfile**:
   - Stores: name, speciality, experience, work_address, mobile_no, image_link
   - `profile_link`: Optional URL for external profiles

4. **symptoms_diseases**:
   - Mirrors Training.csv structure (one IntegerField per symptom column)
   - Used as raw training data source

### **Frontend Patterns**

- **Context + Hooks**: `useAuth()` provides global auth state; `useAuthAxios()` returns axios instance with CSRF auto-handling
- **ProtectedRoute**: Wraps components; checks `isAuthenticated` and `user.role` against `allowedRoles` prop
- **Axios + Credentials**: All requests use `withCredentials: true` to send session cookies
- **CSRF Handling**: getCookie() helper extracts CSRF token; AuthContext.js auto-includes in headers

### **Database Notes**

- PostgreSQL required (settings.py hardcodes `django.db.backends.postgresql`)
- Uses `django.contrib.postgres` for ArrayField, JSONField
- Default port: 5431 (custom, not standard 5432)
- DB name: `disease_prediction`

### **File Naming & Structure**

- Backend apps: lowercase (accounts, predictor)
- Serializers grouped in single `serializers.py` per app
- URL patterns in `urls.py` per app, included in root `backend/urls.py`
- ML model: `predictor/model.pkl` (binary pickle, loaded on-demand)
- Training data: `predictor/Training.csv` (loaded by train/predict views)

---

## Common Developer Workflows

### **Local Development Setup**

```bash
# Backend
cd backend
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver  # Runs on :8000

# Frontend (separate terminal)
cd frontend
npm install
npm start  # Runs on :3000
```

### **Training the ML Model**

1. Ensure `predictor/Training.csv` exists
2. Admin endpoint: `POST /api/predictor/insertpd/` (loads CSV → DB)
3. Admin endpoint: `POST /api/predictor/train/` (trains SVM, creates model.pkl)
4. Prediction uses saved model from disk

### **Adding New Symptoms or Diseases**

- Symptoms are **column headers in Training.csv** — no hardcoded symptom list
- SYMPTOM_TO_INDEX_MAP is built dynamically: `name.lower().replace(' ', '_').replace('-', '_')`
- To add disease → specialist mapping, update the `specialist_map` dict in `predict()` function

### **Authentication Debugging**

- Django Session stored in cookies; frontend extracts `csrftoken` from cookies
- CORS whitelist in settings.py: `http://localhost:3000`, `http://127.0.0.1:3000` (React dev)
- If CSRF errors occur: check `CSRF_TRUSTED_ORIGINS` includes frontend URL

---

## External Dependencies & Critical Configs

- **scikit-learn**: SVM + RandomOverSampler (imblearn)
- **pandas, django-pandas**: CSV loading + model training
- **REST framework**: API serialization + permission classes
- **corsheaders**: CORS middleware (must be first in MIDDLEWARE)
- **axios** (frontend): HTTP client for API calls
- **react-router-dom**: Client-side routing
- **Material-UI**: Component library (Button, TextField, Card, etc.)

---

## Known Quirks & Important Notes

1. **No model scaling**: SVM trained on raw 0/1 features. Prediction vectors must also be 0/1.
2. **Username field**: AppUser has username (used in registration) but `USERNAME_FIELD='email'` — email is auth key.
3. **Profile creation order**: User created first, then profile. If user exists but profile missing, they can't use patient/doctor features.
4. **Specialist mapping incomplete**: Not all 41 diseases have entries in `specialist_map`. Fallback: "General Practitioner".
5. **Port 5431**: PostgreSQL runs on non-standard port; check local DB config.
6. **Static files**: Settings.py points to `frontend/dist/assets` for production builds (React build output).

---

## Testing & Validation

- **Backend tests**: `pytest` or Django test runner (`python manage.py test`)
- **Frontend tests**: Jest via `npm test`
- **Manual integration**: Postman/curl for API endpoints; browser console for frontend issues
- **Model validation**: Compare top-5 predictions against known datasets; check specialist recommendations

---

## Immediate Coding Guidelines

- **Preserve binary features**: Never add StandardScaler to ML pipeline without retraining model
- **Respect role enforcement**: Check user.patientprofile/doctorprofile before allowing access
- **CSRF always**: Axios/fetch requests to Django endpoints must include CSRF token
- **SYMPTOM_TO_INDEX_MAP dynamic**: Don't hardcode symptom indices; always look up from map
- **Timestamps in logs**: Use `datetime.now().strftime('%Y-%m-%d %H:%M')` for medical_history entries
