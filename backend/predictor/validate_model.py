"""Validate retrained model: cross-validation metrics and sample predictions.
Run: python3 validate_model.py
"""
import os
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import classification_report, accuracy_score

BASE = os.path.dirname(os.path.realpath(__file__))
TRAIN_CSV = os.path.join(BASE, 'Training.csv')
MODEL_PKL = os.path.join(BASE, 'model.pkl')

print('Loading data...')
df = pd.read_csv(TRAIN_CSV)
feature_cols = df.columns[:-1].tolist()
X = df[feature_cols].astype(int).values
y = df['prognosis'].values
print('n_samples, n_features =', X.shape)

# Load model
with open(MODEL_PKL, 'rb') as f:
    model = pickle.load(f)
print('Loaded model type:', type(model))

# Cross-validated predictions using a fresh RandomForest (to evaluate expected accuracy)
print('\nRunning Stratified 5-fold CV with RandomForest (class_weight=balanced)...')
rf = RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=42, n_jobs=-1)
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

y_pred = cross_val_predict(rf, X, y, cv=skf, n_jobs=-1)
acc = accuracy_score(y, y_pred)
print(f'Cross-validated accuracy: {acc:.3f}')
print('\nClassification report (macro-averaged metrics):')
print(classification_report(y, y_pred, zero_division=0))

# Sample prediction checks using the trained model
print('\nSample predictions using the saved model (top-5 probabilities):')
classes = model.classes_

# helper to get top-k
def topk_for_vector(vec, k=5):
    probs = model.predict_proba(vec.reshape(1, -1))[0]
    idx = np.argsort(probs)[-k:][::-1]
    return [(classes[i], probs[i]) for i in idx]

# zero vector
zero = np.zeros(X.shape[1], dtype=int)
print('\nZero-vector top5:')
for c,p in topk_for_vector(zero,5):
    print(f'  {c} -> {p:.3f}')

# use representative vectors from the dataset: pick one example per top 8 labels
unique_labels = pd.Series(y).unique()
print('\nRepresentative true-row predictions (one row per some labels):')
sample_labels = list(unique_labels[:12])
for lab in sample_labels:
    row = df[df['prognosis']==lab].iloc[0]
    vec = row[feature_cols].astype(int).values
    top5 = topk_for_vector(vec,5)
    print(f"\nTrue: {lab}")
    for c,p in top5:
        print(f'  {c} -> {p:.3f}')

# Random synthetic symptom combos
import random
print('\nRandom synthetic symptom combos (3-6 symptoms chosen at random):')
for _ in range(10):
    vec = np.zeros(X.shape[1], dtype=int)
    k = random.randint(3,6)
    idxs = random.sample(range(X.shape[1]), k)
    vec[idxs] = 1
    top5 = topk_for_vector(vec,5)
    print('\nSymptoms indices:', idxs)
    for c,p in top5:
        print(f'  {c} -> {p:.3f}')

print('\nValidation complete.')
