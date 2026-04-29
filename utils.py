import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import io
import base64

def analyze_data(df):
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    stats = {}

    for col in numeric_cols:
        stats[col] = {
            'mean': df[col].mean(),
            'median': df[col].median(),
            'correlation': df[numeric_cols].corr()[col].to_dict() if len(numeric_cols) > 1 else {}
        }
    return stats

def clean_data(df):

    df_cleaned = df.drop_duplicates()

    numeric_cols = df_cleaned.select_dtypes(include=[np.number]).columns
    df_cleaned[numeric_cols] = df_cleaned[numeric_cols].fillna(df_cleaned[numeric_cols].mean())

    categorical_cols = df_cleaned.select_dtypes(exclude=[np.number]).columns
    df_cleaned[categorical_cols] = df_cleaned[categorical_cols].fillna('Unknown')

    return df_cleaned

def generate_plot(df):

    numeric_cols = df.select_dtypes(include=[np.number]).columns

    if len(numeric_cols) == 0:
        return None

    plt.figure(figsize=(10, 6))

    for col in numeric_cols:
        plt.plot(df[col].dropna(), label=col)

    plt.title('Data Visualization')
    plt.xlabel('Index')
    plt.ylabel('Values')
    plt.legend()

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    image_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    plt.close()

    return image_base64