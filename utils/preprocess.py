# utils/preprocess.py
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
import pickle
import os

def preprocess_countries_data(countries_df):
    """
    Preprocess countries data for model training
    """
    # Create features
    features = pd.DataFrame()
    
    # Basic features
    features['Renewable_Percentage'] = countries_df['Renewable_Percentage']
    features['Latitude'] = countries_df['Latitude']
    features['Longitude'] = countries_df['Longitude']
    
    # Time-based features (will be added during prediction)
    # These are placeholders
    
    # Create target (simulated carbon intensity based on renewable)
    # In production, this would come from actual measurements
    features['target_carbon_intensity'] = 500 - (countries_df['Renewable_Percentage'] * 4.5)
    features['target_carbon_intensity'] = features['target_carbon_intensity'].clip(30, 500)
    
    # Add noise to make it realistic
    np.random.seed(42)
    features['target_carbon_intensity'] += np.random.normal(0, 15, len(features))
    
    return features

def create_training_features(countries_df):
    """
    Create feature set for XGBoost model training
    """
    # Create time-based features
    hours = np.tile(np.arange(24), len(countries_df))
    days = np.tile(np.arange(7), len(countries_df))
    months = np.tile(np.arange(12), len(countries_df))
    
    # Expand dataset for each hour
    expanded_data = []
    for _, country in countries_df.iterrows():
        for hour in range(24):
            for day in range(7):
                for month in range(12):
                    row = {
                        'country': country['Country'],
                        'renewable_pct': country['Renewable_Percentage'],
                        'latitude': country['Latitude'],
                        'longitude': country['Longitude'],
                        'hour': hour,
                        'day_of_week': day,
                        'month': month + 1,
                        'is_weekend': 1 if day >= 5 else 0,
                        'is_daytime': 1 if 8 <= hour <= 18 else 0
                    }
                    
                    # Calculate target carbon intensity
                    base_carbon = 500 - (country['Renewable_Percentage'] * 4.5)
                    
                    # Time adjustment
                    if 10 <= hour <= 15:  # Peak solar
                        time_factor = 0.65
                    elif 7 <= hour <= 9 or 16 <= hour <= 18:  # Partial
                        time_factor = 0.85
                    else:
                        time_factor = 1.0
                    
                    carbon = base_carbon * time_factor
                    carbon = max(30, min(500, carbon))
                    
                    # Add seasonal variation
                    if month in [5, 6, 7, 8]:  # Summer months
                        carbon *= 0.9
                    elif month in [11, 12, 1, 2]:  # Winter months
                        carbon *= 1.1
                    
                    row['carbon_intensity'] = max(30, min(500, carbon))
                    expanded_data.append(row)
    
    df = pd.DataFrame(expanded_data)
    
    # One-hot encode country
    df = pd.get_dummies(df, columns=['country'])
    
    # Separate features and target
    feature_cols = [col for col in df.columns if col != 'carbon_intensity']
    X = df[feature_cols]
    y = df['carbon_intensity']
    
    return X, y, feature_cols

def save_model_artifacts(model, feature_columns, model_path='model/xgboost_carbon_model.pkl', 
                        features_path='model/feature_columns.pkl'):
    """
    Save trained model and feature columns
    """
    import joblib
    
    # Create model directory if it doesn't exist
    os.makedirs('model', exist_ok=True)
    
    # Save model
    joblib.dump(model, model_path)
    
    # Save feature columns
    with open(features_path, 'wb') as f:
        pickle.dump(feature_columns, f)
    
    print(f"✅ Model saved to {model_path}")
    print(f"✅ Feature columns saved to {features_path}")

def load_model_artifacts(model_path='model/xgboost_carbon_model.pkl', 
                        features_path='model/feature_columns.pkl'):
    """
    Load trained model and feature columns
    """
    import joblib
    
    model = joblib.load(model_path)
    with open(features_path, 'rb') as f:
        feature_columns = pickle.load(f)
    
    return model, feature_columns

if __name__ == "__main__":
    # Test preprocessing
    print("Testing preprocessing functions...")
    
    # Load countries data
    try:
        countries_df = pd.read_csv('countries.csv')
        print(f"✅ Loaded {len(countries_df)} countries")
        
        # Create training features
        X, y, feature_cols = create_training_features(countries_df)
        print(f"✅ Created training dataset with {X.shape[0]} rows, {X.shape[1]} features")
        
        print(f"Feature columns: {feature_cols[:5]}... ({len(feature_cols)} total)")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure countries.csv exists in the root directory")