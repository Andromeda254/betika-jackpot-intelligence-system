#!/usr/bin/env python3
"""
Real ML Training Pipeline with Firecrawl MCP Data
Trains ML models using real historical data scraped with Firecrawl MCP
"""

import asyncio
import json
import logging
import pickle
import numpy as np
from datetime import datetime
from typing import List, Dict, Any
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RealMLTrainingEngine:
    """Real ML training engine using actual historical data"""
    
    def __init__(self):
        self.models = {}
        self.scaler = StandardScaler()
        self.feature_names = []
        self.model_accuracy = {}
        
        logger.info("🤖 Real ML Training Engine initialized")

    def load_real_historical_data(self, filename: str = "real_historical_data.json") -> List[Dict]:
        """Load real historical data"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            logger.info(f"📂 Loaded {len(data)} real historical matches")
            return data
            
        except Exception as e:
            logger.error(f"❌ Error loading real historical data: {e}")
            return []

    def preprocess_real_data(self, matches: List[Dict]) -> tuple:
        """Preprocess real historical data for ML training"""
        logger.info("🔧 Preprocessing real historical data...")
        
        features = []
        labels = []
        
        for match in matches:
            try:
                # Extract features from real match data
                match_features = self._extract_real_features(match)
                features.append(match_features)
                
                # Convert result to numeric label
                result = match.result if hasattr(match, 'result') else match['result']
                if result == 'home':
                    labels.append(0)
                elif result == 'draw':
                    labels.append(1)
                else:  # away
                    labels.append(2)
                    
            except Exception as e:
                logger.error(f"❌ Error processing match {match}: {e}")
                continue
        
        features_array = np.array(features)
        labels_array = np.array(labels)
        
        logger.info(f"✅ Preprocessed {len(features)} real matches with {features_array.shape[1]} features")
        return features_array, labels_array

    def _extract_real_features(self, match) -> List[float]:
        """Extract features from real match data"""
        features = []
        
        # Handle both dataclass and dictionary objects
        if hasattr(match, 'home_odds'):
            # Dataclass object
            home_odds = match.home_odds or 2.0
            draw_odds = match.draw_odds or 3.0
            away_odds = match.away_odds or 3.5
            home_score = match.home_score or 0
            away_score = match.away_score or 0
            home_team = match.home_team or ''
            away_team = match.away_team or ''
            league = match.league or ''
            match_date = match.date or '2024-01-01'
        else:
            # Dictionary object
            home_odds = match.get('home_odds', 2.0)
            draw_odds = match.get('draw_odds', 3.0)
            away_odds = match.get('away_odds', 3.5)
            home_score = match.get('home_score', 0)
            away_score = match.get('away_score', 0)
            home_team = match.get('home_team', '')
            away_team = match.get('away_team', '')
            league = match.get('league', '')
            match_date = match.get('date', '2024-01-01')
        
        features.extend([
            home_odds,
            draw_odds,
            away_odds,
            home_odds / draw_odds if draw_odds > 0 else 1.0,
            away_odds / draw_odds if draw_odds > 0 else 1.0,
            home_odds / away_odds if away_odds > 0 else 1.0,
        ])
        
        features.extend([
            home_score,
            away_score,
            home_score - away_score,  # Score difference
            home_score + away_score,  # Total goals
        ])
        
        home_strength = self._get_real_team_strength(home_team, league)
        away_strength = self._get_real_team_strength(away_team, league)
        
        features.extend([
            home_strength,
            away_strength,
            home_strength - away_strength,
            home_strength + away_strength,
        ])
        
        # League-based features
        league_strength = self._get_league_strength(league)
        features.append(league_strength)
        
        # Date-based features
        date_features = self._extract_date_features(match_date)
        features.extend(date_features)
        
        # Historical form features (simulated based on team strength)
        form_features = self._generate_realistic_form_features(home_team, away_team, league)
        features.extend(form_features)
        
        return features

    def _get_real_team_strength(self, team: str, league: str) -> float:
        """Get realistic team strength based on actual team rankings"""
        # Real team strength rankings (approximate)
        elite_teams = {
            'Premier League': ['Manchester City', 'Arsenal', 'Liverpool', 'Chelsea', 'Manchester United'],
            'La Liga': ['Real Madrid', 'Barcelona', 'Atletico Madrid'],
            'Bundesliga': ['Bayern Munich', 'Borussia Dortmund', 'RB Leipzig'],
            'Serie A': ['Inter Milan', 'AC Milan', 'Juventus', 'Napoli'],
            'Ligue 1': ['PSG', 'Marseille', 'Monaco'],
        }
        
        strong_teams = {
            'Premier League': ['Tottenham', 'Newcastle', 'Brighton', 'West Ham', 'Aston Villa'],
            'La Liga': ['Real Sociedad', 'Villarreal', 'Real Betis', 'Athletic Bilbao'],
            'Bundesliga': ['Bayer Leverkusen', 'Eintracht Frankfurt', 'Freiburg'],
            'Serie A': ['Atalanta', 'Roma', 'Lazio', 'Fiorentina'],
            'Ligue 1': ['Lyon', 'Lille', 'Rennes', 'Nice'],
        }
        
        if team in elite_teams.get(league, []):
            return 0.9 + np.random.normal(0, 0.05)
        elif team in strong_teams.get(league, []):
            return 0.7 + np.random.normal(0, 0.1)
        else:
            return 0.5 + np.random.normal(0, 0.15)

    def _get_league_strength(self, league: str) -> float:
        """Get league strength rating"""
        league_strengths = {
            'Premier League': 0.95,
            'La Liga': 0.90,
            'Bundesliga': 0.85,
            'Serie A': 0.80,
            'Ligue 1': 0.75,
            'Championship': 0.60,
            'Eredivisie': 0.55,
            'Primeira Liga': 0.50
        }
        return league_strengths.get(league, 0.5)

    def _extract_date_features(self, date_str: str) -> List[float]:
        """Extract date-based features"""
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            
            # Season features
            month = date_obj.month
            day_of_year = date_obj.timetuple().tm_yday
            
            # Season indicators
            is_early_season = 1 if month in [8, 9, 10] else 0
            is_mid_season = 1 if month in [11, 12, 1, 2] else 0
            is_late_season = 1 if month in [3, 4, 5] else 0
            
            return [month, day_of_year, is_early_season, is_mid_season, is_late_season]
            
        except:
            return [6, 150, 0, 1, 0]  # Default values

    def _generate_realistic_form_features(self, home_team: str, away_team: str, league: str) -> List[float]:
        """Generate realistic form features based on team strength"""
        home_strength = self._get_real_team_strength(home_team, league)
        away_strength = self._get_real_team_strength(away_team, league)
        
        # Generate form based on team strength
        home_form_score = max(0, min(1, home_strength + np.random.normal(0, 0.2)))
        away_form_score = max(0, min(1, away_strength + np.random.normal(0, 0.2)))
        
        return [home_form_score, away_form_score]

    def train_real_models(self, features: np.ndarray, labels: np.ndarray):
        """Train ML models on real historical data"""
        logger.info("🤖 Training ML models on real historical data...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            features, labels, test_size=0.2, random_state=42, stratify=labels
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Set feature names
        self.feature_names = [
            'home_odds', 'draw_odds', 'away_odds', 'home_draw_ratio', 'away_draw_ratio', 'home_away_ratio',
            'home_score', 'away_score', 'score_diff', 'total_goals',
            'home_strength', 'away_strength', 'strength_diff', 'combined_strength',
            'league_strength', 'month', 'day_of_year', 'early_season', 'mid_season', 'late_season',
            'home_form', 'away_form'
        ]
        
        # Train Random Forest
        logger.info("🌲 Training Random Forest on real data...")
        rf_model = RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        rf_model.fit(X_train_scaled, y_train)
        
        # Evaluate Random Forest
        rf_pred = rf_model.predict(X_test_scaled)
        rf_accuracy = accuracy_score(y_test, rf_pred)
        
        logger.info(f"✅ Random Forest accuracy on real data: {rf_accuracy:.3f}")
        
        # Train Neural Network
        logger.info("🧠 Training Neural Network on real data...")
        nn_model = MLPClassifier(
            hidden_layer_sizes=(100, 50, 25),
            activation='relu',
            solver='adam',
            alpha=0.001,
            learning_rate='adaptive',
            max_iter=1000,
            random_state=42
        )
        nn_model.fit(X_train_scaled, y_train)
        
        # Evaluate Neural Network
        nn_pred = nn_model.predict(X_test_scaled)
        nn_accuracy = accuracy_score(y_test, nn_pred)
        
        logger.info(f"✅ Neural Network accuracy on real data: {nn_accuracy:.3f}")
        
        # Store models
        self.models = {
            'random_forest': rf_model,
            'neural_network': nn_model
        }
        
        self.model_accuracy = {
            'random_forest': rf_accuracy,
            'neural_network': nn_accuracy
        }
        
        # Print detailed classification report
        logger.info("📊 Classification Report (Random Forest on Real Data):")
        print(classification_report(y_test, rf_pred, target_names=['Home', 'Draw', 'Away']))
        
        logger.info("📊 Classification Report (Neural Network on Real Data):")
        print(classification_report(y_test, nn_pred, target_names=['Home', 'Draw', 'Away']))

    def save_real_models(self, filepath: str = "real_trained_ml_models.pkl"):
        """Save trained models to file"""
        try:
            model_data = {
                'models': self.models,
                'scaler': self.scaler,
                'feature_names': self.feature_names,
                'model_accuracy': self.model_accuracy,
                'training_date': datetime.now().isoformat(),
                'data_source': 'real_firecrawl_historical'
            }
            
            with open(filepath, 'wb') as f:
                pickle.dump(model_data, f)
            
            logger.info(f"💾 Real ML models saved to {filepath}")
            
        except Exception as e:
            logger.error(f"❌ Error saving real ML models: {e}")

async def main():
    """Main function to run real ML training pipeline"""
    logger.info("🚀 Starting Real ML Training Pipeline with Firecrawl MCP Data...")
    logger.info("=" * 70)
    
    # Step 1: Scrape real historical data
    logger.info("📊 Step 1: Scraping real historical data with Firecrawl MCP...")
    from real_firecrawl_historical_scraper import RealFirecrawlHistoricalScraper
    
    scraper = RealFirecrawlHistoricalScraper()
    real_matches = await scraper.scrape_real_historical_data()
    
    if not real_matches:
        logger.error("❌ No real historical data scraped!")
        return
    
    # Save real historical data
    scraper.save_real_historical_data(real_matches)
    logger.info(f"✅ Scraped {len(real_matches)} real historical matches")
    
    # Step 2: Train ML models on real data
    logger.info("🤖 Step 2: Training ML models on real historical data...")
    
    training_engine = RealMLTrainingEngine()
    
    # Load and preprocess real data
    features, labels = training_engine.preprocess_real_data(real_matches)
    
    if len(features) == 0:
        logger.error("❌ No features extracted from real data!")
        return
    
    # Train models
    training_engine.train_real_models(features, labels)
    
    # Save models
    training_engine.save_real_models()
    
    # Step 3: Test the real models
    logger.info("🧪 Step 3: Testing real ML models...")
    
    # Load the real models
    with open('real_trained_ml_models.pkl', 'rb') as f:
        real_models = pickle.load(f)
    
    logger.info("📊 Real ML Training Results:")
    logger.info(f"   Random Forest Accuracy: {real_models['model_accuracy']['random_forest']:.3f}")
    logger.info(f"   Neural Network Accuracy: {real_models['model_accuracy']['neural_network']:.3f}")
    logger.info(f"   Training Date: {real_models['training_date']}")
    logger.info(f"   Data Source: {real_models['data_source']}")
    
    logger.info("🎯 Real ML Training Pipeline Complete!")
    logger.info("=" * 70)
    logger.info("📊 Real historical matches scraped: {}".format(len(real_matches)))
    logger.info("🤖 ML models trained: Random Forest, Neural Network")
    logger.info("🎯 Models trained on REAL historical data")
    logger.info("💾 Real models saved for dashboard integration")

if __name__ == "__main__":
    asyncio.run(main())
