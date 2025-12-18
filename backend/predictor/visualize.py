# visualize.py

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from imblearn.over_sampling import RandomOverSampler
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay
from sklearn.decomposition import PCA
import json

# --- 1. Load Data and Calculate Frequency ---

# 1. Load the CSV file
# NOTE: Ensure the path is correct if running from the project root: 'backend/predictor/Training.csv'
df = pd.read_csv('Training.csv')

# 2. Isolate symptom columns (assuming 'prognosis' is the last column)
symptom_data = df.iloc[:, :-1] 

# Calculate the total count of '1's for every symptom column
symptom_counts = symptom_data.sum(axis=0)

# Sort the results
symptom_counts = symptom_counts.sort_values(ascending=False)

# Convert the results into a clean DataFrame for plotting
symptom_freq_df = symptom_counts.reset_index()
symptom_freq_df.columns = ['Symptom', 'Count']

# --- 3. Generate the Symptom Frequency Bar Chart ---

# Select the top 20 symptoms for visualization
top_20_symptoms = symptom_freq_df.head(20)

sns.set_style("whitegrid")
plt.figure(figsize=(12, 6))

sns.barplot(x='Symptom', y='Count', data=top_20_symptoms, palette="viridis")

plt.title('Top 20 Most Frequent Symptoms in Training Data', fontsize=16)
plt.xlabel('Symptom', fontsize=12)
plt.ylabel('Frequency (Total Count)', fontsize=12)

plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('symptom_frequency_bar_chart.png')
print("Chart successfully saved as 'symptom_frequency_bar_chart.png'")


# --- 4. Disease Distribution Bar Chart (Class Balance Check) ---

disease_counts = df['prognosis'].value_counts()
disease_freq_df = disease_counts.reset_index()
disease_freq_df.columns = ['Disease', 'Count']

print("\n--- Disease Counts (Top 10) ---")
print(disease_freq_df.head(10))

plt.figure(figsize=(15, 7))

sns.barplot(x='Disease', y='Count', data=disease_freq_df, palette="magma")

plt.title('Distribution of Disease Classes in Original Training Data', fontsize=16)
plt.xlabel('Disease (Prognosis)', fontsize=12)
plt.ylabel('Number of Samples', fontsize=12)

plt.xticks(rotation=90, ha='right', fontsize=10)
plt.tight_layout()

plt.savefig('disease_distribution_bar_chart.png')
print("\nChart saved as 'disease_distribution_bar_chart.png'")


# ----------------------------------------------------------------------------------
# --- 4.5. Box Plot: Symptom Presence Across Diseases ---
# ----------------------------------------------------------------------------------

# Choose a symptom to analyze (e.g., the most frequent one)
symptom_to_plot = symptom_freq_df['Symptom'].iloc[0] # Gets the highest frequency symptom

print(f"\n--- Generating Box Plot for Symptom: {symptom_to_plot} ---")

sns.set_style("whitegrid")
plt.figure(figsize=(15, 6))

# Create Box Plot
sns.boxplot(
    x='prognosis', 
    y=symptom_to_plot, 
    data=df, 
    palette="coolwarm"
)

plt.title(f'Presence of "{symptom_to_plot}" across Disease Classes', fontsize=16)
plt.xlabel('Disease (Prognosis)', fontsize=12)
plt.ylabel(f'Symptom Presence ({symptom_to_plot})', fontsize=12)
plt.xticks(rotation=90, ha='right', fontsize=10)
plt.tight_layout()
plt.savefig(f'boxplot_{symptom_to_plot}.png')
print(f"Chart saved as 'boxplot_{symptom_to_plot}.png'")


# --- 5. Model Setup & Performance Metrics ---

print("\n--- Starting Model Training and Evaluation ---")

X = df.iloc[:, :-1].values
Y = df.iloc[:, -1].values

X_train, X_test, Y_train, Y_test = train_test_split(X, Y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

ros = RandomOverSampler(random_state=42)
X_train_resampled, Y_train_resampled = ros.fit_resample(X_train_scaled, Y_train)
print(f"Data Resampled: Training samples increased from {len(X_train)} to {len(X_train_resampled)}")


svm_model = SVC(probability=True, random_state=42)
svm_model.fit(X_train_resampled, Y_train_resampled)

Y_pred = svm_model.predict(X_test_scaled)

report = classification_report(Y_test, Y_pred, output_dict=True, zero_division=0)
print("\n--- Full Classification Report ---")
print(json.dumps(report, indent=4))

# --- 6. PCA Scatter Plot for Class Separation ---

print("\n--- Generating PCA Scatter Plot for Class Separation ---")

pca = PCA(n_components=2, random_state=42)
X_pca = pca.fit_transform(X_train_scaled)

pca_df = pd.DataFrame(data=X_pca, columns=['Principal_Component_1', 'Principal_Component_2'])
pca_df['Disease'] = Y_train

plt.figure(figsize=(12, 10))

sns.scatterplot(
    x='Principal_Component_1', 
    y='Principal_Component_2', 
    hue='Disease',
    data=pca_df.sample(frac=0.5, random_state=42), 
    palette="tab20", 
    alpha=0.7,
    s=20 
)

plt.title('Disease Class Separation (PCA Projection)', fontsize=16)
plt.xlabel(f'Principal Component 1 ({pca.explained_variance_ratio_[0]*100:.2f}% Variance)', fontsize=12)
plt.ylabel(f'Principal Component 2 ({pca.explained_variance_ratio_[1]*100:.2f}% Variance)', fontsize=12)
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', title='Disease')
plt.tight_layout()

plt.savefig('pca_scatter_plot.png')
print("Chart saved as 'pca_scatter_plot.png'")


# --- 7. Extract F1-Scores for Plotting ---

f1_data = []
for disease, metrics in report.items():
    if disease not in ['accuracy', 'macro avg', 'weighted avg']:
        f1_data.append({'Disease': disease, 'F1_Score': metrics['f1-score']})

f1_df = pd.DataFrame(f1_data).sort_values(by='F1_Score', ascending=False)


# --- 8. F1-Score Bar Chart Visualization ---

plt.figure(figsize=(15, 7))

sns.barplot(x='Disease', y='F1_Score', data=f1_df, palette="RdYlGn")

plt.title('F1-Score Performance per Disease Class on Test Data', fontsize=16)
plt.xlabel('Disease (Prognosis)', fontsize=12)
plt.ylabel('F1-Score (0.0 to 1.0)', fontsize=12)

avg_f1 = report['macro avg']['f1-score']
plt.axhline(avg_f1, color='r', linestyle='--', linewidth=2, label=f'Macro Avg F1: {avg_f1:.2f}')
plt.legend()

plt.xticks(rotation=90, ha='right', fontsize=10)
plt.ylim(0.0, 1.05) 
plt.tight_layout()

plt.savefig('f1_score_bar_chart.png')
print("\nChart saved as 'f1_score_bar_chart.png'")


# ----------------------------------------------------------------------------------
# --- 9. Confusion Matrix (Model Performance) (NEW BLOCK) 🎯 ---
# ----------------------------------------------------------------------------------

print("\n--- Generating Confusion Matrix ---")

# 1. Calculate the Confusion Matrix
cm = confusion_matrix(Y_test, Y_pred)

# 2. Configure the Plot
sns.set_style("white")
plt.figure(figsize=(15, 15)) # Make the figure large for many classes

# 3. Use ConfusionMatrixDisplay for clean visualization
# display_labels should be the list of unique disease names/classes
cm_display = ConfusionMatrixDisplay(
    confusion_matrix=cm, 
    display_labels=svm_model.classes_ 
)

# Plot the matrix
cm_display.plot(
    cmap='Blues', 
    xticks_rotation=90, 
    ax=plt.gca(),
    values_format='d' # Display counts as integers
)

plt.title('Confusion Matrix on Test Data', fontsize=16)
plt.tight_layout()
plt.savefig('confusion_matrix.png')
print("Chart saved as 'confusion_matrix.png'")