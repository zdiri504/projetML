import requests
import pandas as pd
import os
from tqdm import tqdm

def download_kaggle_dataset():
    """Télécharger le dataset depuis Kaggle (nécessite kaggle API)"""
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
        
        # Télécharger European Soccer Database
        api.dataset_download_files(
            'hugomathien/soccer',
            path='data/raw',
            unzip=True
        )
        print("✅ Dataset téléchargé avec succès")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        print("\nAlternative: Téléchargez manuellement depuis:")
        print("https://www.kaggle.com/datasets/hugomathien/soccer")
        print("\nEt placez le fichier dans data/raw/")

def download_sample_data():
    """Télécharger un dataset d'exemple"""
    url = "https://raw.githubusercontent.com/football-data/football-data.github.io/master/_data/matches.csv"
    
    print("Téléchargement des données d'exemple...")
    response = requests.get(url)
    
    with open('data/raw/sample_data.csv', 'wb') as f:
        f.write(response.content)
    
    print("✅ Données d'exemple téléchargées")

if __name__ == "__main__":
    os.makedirs('data/raw', exist_ok=True)
    download_sample_data()