from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import joblib
import numpy as np
import pandas as pd
import json
import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

app = Flask(__name__)
CORS(app)  # Autoriser les requêtes cross-origin

# Charger les modèles
MODELS_PATH = 'models/'

try:
    model_home = joblib.load(f'{MODELS_PATH}/model_home.pkl')
    model_away = joblib.load(f'{MODELS_PATH}/model_away.pkl')
    scaler = joblib.load(f'{MODELS_PATH}/scaler.pkl')
    label_encoder = joblib.load(f'{MODELS_PATH}/label_encoder.pkl')
    
    with open(f'{MODELS_PATH}/teams.json', 'r') as f:
        teams = json.load(f)
    
    print("✅ Modèles chargés avec succès")
except Exception as e:
    print(f"❌ Erreur lors du chargement des modèles: {e}")
    model_home = model_away = scaler = label_encoder = None
    teams = []

@app.route('/')
def home():
    """Page d'accueil"""
    return render_template('index.html')

@app.route('/api/teams', methods=['GET'])
def get_teams():
    """Récupérer la liste des équipes"""
    return jsonify({
        'success': True,
        'teams': teams,
        'count': len(teams)
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    """Faire une prédiction"""
    if not model_home or not model_away:
        return jsonify({'error': 'Modèles non chargés'}), 500
    
    try:
        data = request.get_json()
        
        # Validation des données
        required_fields = ['home_team', 'away_team']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Champ manquant: {field}'}), 400
        
        home_team = data['home_team']
        away_team = data['away_team']
        
        # Vérifier si les équipes sont connues
        if home_team not in teams or away_team not in teams:
            return jsonify({'error': 'Équipe non reconnue'}), 400
        
        # Préparer les features
        home_encoded = label_encoder.transform([home_team])[0]
        away_encoded = label_encoder.transform([away_team])[0]
        
        # Features par défaut (dans un vrai projet, utiliser des données historiques)
        features = np.array([[home_encoded, away_encoded, 1.5, 1.2, 0.6, 0.4]])
        
        # Normaliser
        features_scaled = scaler.transform(features)
        
        # Prédictions
        home_goals = model_home.predict(features_scaled)[0]
        away_goals = model_away.predict(features_scaled)[0]
        
        # Arrondir et s'assurer d'avoir des valeurs valides
        home_goals = max(0, round(home_goals))
        away_goals = max(0, round(away_goals))
        
        # Déterminer le résultat
        if home_goals > away_goals:
            result = 'Victoire domicile'
            winner = home_team
        elif home_goals < away_goals:
            result = 'Victoire extérieur'
            winner = away_team
        else:
            result = 'Match nul'
            winner = None
        
        return jsonify({
            'success': True,
            'prediction': {
                'home_team': home_team,
                'away_team': away_team,
                'home_goals': int(home_goals),
                'away_goals': int(away_goals),
                'score': f'{home_goals}-{away_goals}',
                'result': result,
                'winner': winner,
                'total_goals': home_goals + away_goals
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Vérifier l'état de l'API"""
    return jsonify({
        'status': 'healthy',
        'models_loaded': model_home is not None and model_away is not None
    })

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)