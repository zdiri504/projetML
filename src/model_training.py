from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
import joblib
import pandas as pd
import numpy as np

class ModelTrainer:
    def __init__(self, df, target_home='home_goals', target_away='away_goals'):
        self.df = df
        self.target_home = target_home
        self.target_away = target_away
        self.models = {}
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        
    def prepare_features(self):
        """Préparer les features pour l'entraînement"""
        # Encoder les équipes
        all_teams = pd.concat([self.df['home_team'], self.df['away_team']]).unique()
        self.label_encoder.fit(all_teams)
        
        self.df['home_team_encoded'] = self.label_encoder.transform(self.df['home_team'])
        self.df['away_team_encoded'] = self.label_encoder.transform(self.df['away_team'])
        
        # Sélectionner les features
        features = [
            'home_team_encoded', 'away_team_encoded',
            'home_avg_goals', 'away_avg_goals',
            'home_form', 'away_form'
        ]
        
        X = self.df[features]
        y_home = self.df[self.target_home]
        y_away = self.df[self.target_away]
        
        # Séparer train/test
        X_train, X_test, y_train_home, y_test_home, y_train_away, y_test_away = train_test_split(
            X, y_home, y_away, test_size=0.2, random_state=42
        )
        
        # Normaliser
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        return X_train_scaled, X_test_scaled, y_train_home, y_test_home, y_train_away, y_test_away
    
    def train_models(self):
        """Entraîner les modèles"""
        X_train, X_test, y_train_home, y_test_home, y_train_away, y_test_away = self.prepare_features()
        
        # Modèle pour les buts à domicile
        print("Entraînement du modèle pour les buts à domicile...")
        model_home = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        model_home.fit(X_train, y_train_home)
        self.models['home'] = model_home
        
        # Modèle pour les buts à l'extérieur
        print("Entraînement du modèle pour les buts à l'extérieur...")
        model_away = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        model_away.fit(X_train, y_train_away)
        self.models['away'] = model_away
        
        return X_test, y_test_home, y_test_away
    
    def save_models(self, path='models/'):
        """Sauvegarder les modèles"""
        import os
        os.makedirs(path, exist_ok=True)
        
        joblib.dump(self.models['home'], f'{path}/model_home.pkl')
        joblib.dump(self.models['away'], f'{path}/model_away.pkl')
        joblib.dump(self.scaler, f'{path}/scaler.pkl')
        joblib.dump(self.label_encoder, f'{path}/label_encoder.pkl')
        
        # Sauvegarder la liste des équipes
        teams = sorted(self.label_encoder.classes_)
        import json
        with open(f'{path}/teams.json', 'w') as f:
            json.dump(teams.tolist() if hasattr(teams, 'tolist') else list(teams), f)
        
        print(f"Modèles sauvegardés dans {path}")