import pandas as pd
import numpy as np
import yaml
import os

class DataPreprocessor:
    def __init__(self, config_path='config/config.yaml'):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
    def load_data(self):
        """Charger les données depuis le fichier CSV"""
        data_path = self.config['data']['raw_path']
        if not os.path.exists(data_path):
            raise FileNotFoundError(f"Le fichier {data_path} n'existe pas")
        
        df = pd.read_csv(data_path, encoding='utf-8')
        print(f"Données chargées : {df.shape[0]} lignes, {df.shape[1]} colonnes")
        return df
    
    def clean_data(self, df):
        """Nettoyer les données"""
        # Supprimer les doublons
        df = df.drop_duplicates()
        
        # Gérer les valeurs manquantes
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            df[col] = df[col].fillna(df[col].median())
        
        # Convertir les dates
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        
        return df
    
    def save_processed_data(self, df):
        """Sauvegarder les données nettoyées"""
        processed_path = self.config['data']['processed_path']
        os.makedirs(os.path.dirname(processed_path), exist_ok=True)
        df.to_csv(processed_path, index=False)
        print(f"Données sauvegardées dans {processed_path}")
        
    def run(self):
        """Exécuter tout le pipeline de prétraitement"""
        print("=== Début du prétraitement des données ===")
        df = self.load_data()
        df = self.clean_data(df)
        self.save_processed_data(df)
        print("=== Fin du prétraitement ===")
        return df