"""Clean Training.csv (drop exact duplicates), back it up, retrain a RandomForest classifier with class balancing,
and save a calibrated model.pkl. Prints diagnostics to stdout.

Usage: python3 retrain_clean.py
"""
import os
import pickle
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.calibration import CalibratedClassifierCV

BASE = os.path.dirname(os.path.realpath(__file__))
TRAIN_CSV = os.path.join(BASE, 'Training.csv')
BACKUP_CSV = os.path.join(BASE, 'Training.original.csv')
MODEL_PKL = os.path.join(BASE, 'model.pkl')

print('Loading', TRAIN_CSV)
df = pd.read_csv(TRAIN_CSV)
print('Original shape:', df.shape)

# Backup original if not already backed up
if not os.path.exists(BACKUP_CSV):
    df.to_csv(BACKUP_CSV, index=False)
    print('Backed up original Training.csv to', BACKUP_CSV)
else:
    print('Backup already exists at', BACKUP_CSV)

# Clean: strip prognosis, drop exact duplicate rows
df['prognosis'] = df['prognosis'].astype(str).str.strip()
df_clean = df.drop_duplicates().reset_index(drop=True)
print('After drop_duplicates shape:', df_clean.shape)
print('\nCounts per label (sample):')
print(df_clean['prognosis'].value_counts().head(20))

# Save cleaned CSV (overwrite Training.csv)
df_clean.to_csv(TRAIN_CSV, index=False)
print('\nWrote cleaned Training.csv')

# Prepare data for training
feature_cols = df_clean.columns[:-1].tolist()
X = df_clean[feature_cols].astype(int).values
y = df_clean['prognosis'].values

# Use RandomForest with class_weight='balanced'
clf = RandomForestClassifier(n_estimators=500, class_weight='balanced', random_state=42, n_jobs=-1)
print('\nTraining RandomForest...')
clf.fit(X, y)

# Try calibrating probabilities using a small validation holdout if possible
try:
    if len(y) >= 50:
        # Use a holdout for calibration to avoid small-fold issues
        X_train, X_cal, y_train, y_cal = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        clf2 = RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=42, n_jobs=-1)
        clf2.fit(X_train, y_train)
        cal = CalibratedClassifierCV(base_estimator=clf2, method='sigmoid', cv='prefit')
        print('Calibrating probabilities on holdout set...')
        cal.fit(X_cal, y_cal)
        model_to_save = cal
    else:
        print('Not enough data for calibration; saving raw RandomForest')
        model_to_save = clf
except Exception as e:
    print('Calibration failed:', e)
    model_to_save = clf

# Save model
with open(MODEL_PKL, 'wb') as f:
    pickle.dump(model_to_save, f)
print('Saved model to', MODEL_PKL)

# Quick diagnostics
print('\nQuick diagnostics:')
model = model_to_save
p0 = model.predict_proba(np.zeros((1, X.shape[1]), dtype=int))[0]
idx0 = np.argsort(p0)[-10:][::-1]
print('\nTop10 for zero-input:')
for i in idx0:
    print(f"{i}: {model.classes_[i]} -> {p0[i]:.6f}")

x1 = np.zeros((1, X.shape[1]), dtype=int)
x1[0,0] = 1
p1 = model.predict_proba(x1)[0]
idx1 = np.argsort(p1)[-10:][::-1]
print('\nTop10 for single-symptom input (first feature=1):')
for i in idx1:
    print(f"{i}: {model.classes_[i]} -> {p1[i]:.6f}")

print('\nDone.')
