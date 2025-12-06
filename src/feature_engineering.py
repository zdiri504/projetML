import pandas as pd
import numpy as np

class FeatureEngineer:
    def __init__(self):
        pass
    
    def create_basic_features(self, df):
        """Créer les features de base"""
        df_copy = df.copy()
        
        # Résultat du match
        df_copy['result'] = df_copy.apply(
            lambda x: 'H' if x['home_goals'] > x['away_goals'] else 
                     ('A' if x['home_goals'] < x['away_goals'] else 'D'), 
            axis=1
        )
        
        # Total de buts
        df_copy['total_goals'] = df_copy['home_goals'] + df_copy['away_goals']
        
        # Différence de buts
        df_copy['goal_difference'] = df_copy['home_goals'] - df_copy['away_goals']
        
        return df_copy
    
    def create_historical_features(self, df):
        """Créer des features historiques"""
        df = df.sort_values(['date', 'home_team']).reset_index(drop=True)
        
        features = []
        
        for team in pd.concat([df['home_team'], df['away_team']]).unique():
            team_matches = df[(df['home_team'] == team) | (df['away_team'] == team)]
            team_matches = team_matches.sort_values('date')
            
            # Moyenne mobile des buts marqués
            team_matches[f'{team}_goals_scored'] = team_matches.apply(
                lambda x: x['home_goals'] if x['home_team'] == team else x['away_goals'], axis=1
            )
            team_matches[f'{team}_avg_goals'] = team_matches[f'{team}_goals_scored'].rolling(5, min_periods=1).mean().shift(1)
            
            # Forme récente (points : 3 pour victoire, 1 pour nul, 0 pour défaite)
            team_matches[f'{team}_points'] = team_matches.apply(
                lambda x: 3 if (x['home_team'] == team and x['result'] == 'H') or 
                               (x['away_team'] == team and x['result'] == 'A') 
                          else (1 if x['result'] == 'D' else 0), 
                axis=1
            )
            team_matches[f'{team}_form'] = team_matches[f'{team}_points'].rolling(5, min_periods=1).mean().shift(1)
            
            features.append(team_matches[[f'{team}_avg_goals', f'{team}_form']])
        
        return df