# visualize_data.py

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --- Step 1 & 2: Load Data and Calculate Frequency ---

# 1. Load the CSV file
# IMPORTANT: Ensure Training.csv is in the same directory as this script!
df = pd.read_csv('Training.csv')

# 2. Isolate symptom columns (assuming 'prognosis' is the last column)
# We select all columns except the last one (the target)
symptom_data = df.iloc[:, :-1] 

# Calculate the total count of '1's for every symptom column
symptom_counts = symptom_data.sum(axis=0)

# Sort the results
symptom_counts = symptom_counts.sort_values(ascending=False)

# Convert the results into a clean DataFrame for plotting
symptom_freq_df = symptom_counts.reset_index()
symptom_freq_df.columns = ['Symptom', 'Count']

# --- Step 3: Generate the Bar Chart ---

# Select the top 20 symptoms for visualization
top_20_symptoms = symptom_freq_df.head(20)

# Configure the plot
sns.set_style("whitegrid")
plt.figure(figsize=(12, 6))

# Create the bar chart
sns.barplot(x='Symptom', y='Count', data=top_20_symptoms, palette="viridis")

# Add Title and Labels
plt.title('Top 20 Most Frequent Symptoms in Training Data', fontsize=16)
plt.xlabel('Symptom', fontsize=12)
plt.ylabel('Frequency (Total Count)', fontsize=12)

# Rotate X-axis labels and save
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('symptom_frequency_bar_chart.png')
print("Chart successfully saved as 'symptom_frequency_bar_chart.png'")