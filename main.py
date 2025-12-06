# Créer un fichier main.py
from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer
from src.model_training import ModelTrainer

def main():
    # 1. Prétraitement
    preprocessor = DataPreprocessor()
    df = preprocessor.run()
    
    # 2. Feature engineering
    engineer = FeatureEngineer()
    df = engineer.create_basic_features(df)
    df = engineer.create_historical_features(df)
    
    # 3. Entraînement
    trainer = ModelTrainer(df)
    X_test, y_test_home, y_test_away = trainer.train_models()
    trainer.save_models()
    
    print("✅ Pipeline exécuté avec succès!")

if __name__ == "__main__":
    main()