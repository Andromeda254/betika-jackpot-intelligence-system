#!/usr/bin/env python3

"""
Real ML Training Pipeline
Combines Firecrawl historical data scraping with real ML model training
"""

import asyncio
import logging
from datetime import datetime
import json
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    """Main training pipeline"""
    logger.info("🚀 Starting Real ML Training Pipeline...")
    logger.info("=" * 60)
    
    try:
        # Step 1: Scrape historical data using Firecrawl
        logger.info("📊 Step 1: Scraping historical data with Firecrawl MCP...")
        from firecrawl_historical_scraper import FirecrawlHistoricalScraper
        
        scraper = FirecrawlHistoricalScraper()
        historical_matches = await scraper.scrape_all_leagues()
        
        # Save scraped data
        scraper.save_scraped_data(historical_matches, "training_data.json")
        logger.info(f"✅ Scraped {len(historical_matches)} historical matches")
        
        # Step 2: Train ML models
        logger.info("🤖 Step 2: Training ML models...")
        from real_ml_prediction_engine import RealMLPredictionEngine
        
        ml_engine = RealMLPredictionEngine()
        
        # Convert historical matches to training format
        training_matches = []
        for match in historical_matches:
            from real_ml_prediction_engine import MatchData
            
            # Convert form data
            home_form = ['W', 'D', 'L', 'W', 'D']  # Default form
            away_form = ['L', 'W', 'D', 'L', 'W']  # Default form
            head_to_head = ['D', 'W', 'L', 'D', 'W']  # Default H2H
            
            training_match = MatchData(
                home_team=match.home_team,
                away_team=match.away_team,
                home_goals=match.home_score,
                away_goals=match.away_score,
                result=match.result,
                date=datetime.strptime(match.date, '%Y-%m-%d'),
                league=match.league,
                home_form=home_form,
                away_form=away_form,
                head_to_head=head_to_head,
                home_odds=match.home_odds or 2.0,
                draw_odds=match.draw_odds or 3.0,
                away_odds=match.away_odds or 3.5
            )
            training_matches.append(training_match)
        
        # Prepare training data
        X, y = ml_engine.prepare_training_data(training_matches)
        
        # Train models
        accuracies = ml_engine.train_models(X, y)
        
        # Save trained models
        ml_engine.save_models("trained_ml_models.pkl")
        
        logger.info("✅ ML models trained successfully!")
        logger.info(f"   Random Forest Accuracy: {accuracies.get('random_forest', 0):.3f}")
        logger.info(f"   Neural Network Accuracy: {accuracies.get('neural_network', 0):.3f}")
        
        # Step 3: Test the integrated system
        logger.info("🧪 Step 3: Testing integrated system...")
        from odds_comparison_engine import PrimaryJackpotIntelligenceEngine
        
        intelligence_engine = PrimaryJackpotIntelligenceEngine()
        intelligence_data = intelligence_engine.process_jackpot_intelligence()
        
        # Display results
        logger.info("📊 Intelligence Results:")
        for match_id, intelligence in intelligence_data.items():
            logger.info(f"   {match_id}: {intelligence.home_team} vs {intelligence.away_team}")
            logger.info(f"      Prediction: {intelligence.ml_prediction}")
            logger.info(f"      Confidence: {intelligence.ml_confidence:.3f}")
            logger.info(f"      Intelligence Score: {intelligence.intelligence_score:.3f}")
        
        # Step 4: Save intelligence data for dashboard
        logger.info("💾 Step 4: Saving intelligence data...")
        
        dashboard_data = {
            'timestamp': datetime.now().isoformat(),
            'intelligence_data': {}
        }
        
        for match_id, intelligence in intelligence_data.items():
            dashboard_data['intelligence_data'][match_id] = {
                'home_team': intelligence.home_team,
                'away_team': intelligence.away_team,
                'match_time': intelligence.match_time,
                'betika_odds': intelligence.betika_odds,
                'ml_prediction': intelligence.ml_prediction,
                'ml_confidence': intelligence.ml_confidence,
                'intelligence_score': intelligence.intelligence_score,
                'arbitrage_opportunity': intelligence.arbitrage_opportunity,
                'arbitrage_percentage': intelligence.arbitrage_percentage,
                'recommendation': intelligence.recommendation
            }
        
        # Ensure dashboard_data directory exists
        os.makedirs("dashboard_data", exist_ok=True)
        
        with open("dashboard_data/intelligence_data.json", "w") as f:
            json.dump(dashboard_data, f, indent=2)
        
        logger.info("✅ Intelligence data saved to dashboard_data/intelligence_data.json")
        
        # Step 5: Summary
        logger.info("🎯 Training Pipeline Complete!")
        logger.info("=" * 60)
        logger.info(f"📊 Historical matches scraped: {len(historical_matches)}")
        logger.info(f"🤖 ML models trained: Random Forest, Neural Network")
        logger.info(f"🎯 Intelligence predictions generated: {len(intelligence_data)}")
        logger.info(f"💾 Data saved for dashboard integration")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"❌ Error in training pipeline: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())

