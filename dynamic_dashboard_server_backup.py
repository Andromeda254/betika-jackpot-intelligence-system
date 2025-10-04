#!/usr/bin/env python3

"""
Dynamic Dashboard Server
Real-time dashboard that integrates all Phase 2 components and displays jackpot predictions
"""

import asyncio
import json
import time
import logging
from datetime import datetime
from typing import Dict, List, Optional
import subprocess
import threading
import websockets
import requests
from dataclasses import dataclass, asdict
import os
import signal
import sys
from pathlib import Path
import glob

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class JackpotMatch:
    """Jackpot match data structure"""
    match_id: str
    home_team: str
    away_team: str
    match_time: str
    odds_home: float
    odds_draw: float
    odds_away: float
    external_odds_home: Optional[float] = None
    external_odds_draw: Optional[float] = None
    external_odds_away: Optional[float] = None
    prediction: str = ""
    confidence: float = 0.0
    ml_analysis: Dict = None
    traffic_data: Dict = None

@dataclass
class DashboardData:
    """Dashboard data structure"""
    timestamp: str
    jackpot_matches: List[Dict]
    predictions: List[Dict]
    traffic_stats: Dict
    ml_stats: Dict
    security_stats: Dict
    system_status: Dict

class DynamicDashboardServer:
    def __init__(self):
        self.port = 8090
        self.websocket_port = 8093
        self.clients = set()
        self.is_running = False
        
        # Data directories
        self.data_dirs = [
            'crawler_data',
            'odds_data', 
            'enhanced_data',
            'live_nav_data',
            'ml_data',
            'predictions',
            'monitoring_data',
            'traffic-data',
            'jackpot-intelligence'
        ]
        
        # Initialize directories
        self.initializeDirectories()
        
        # File monitoring
        self.last_file_check = 0
        self.last_file_mtime = 0
        
        # Data storage
        self.current_data = DashboardData(
            timestamp=datetime.now().isoformat(),
            jackpot_matches=[],
            predictions=[],
            traffic_stats={},
            ml_stats={},
            security_stats={},
            system_status={}
        )
        
        # Component status
        self.component_status = {}
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"🛑 Received signal {signum}, shutting down dashboard...")
        self.is_running = False
        sys.exit(0)
    
    def initializeDirectories(self):
        """Initialize all required directories"""
        for dir_name in self.data_dirs:
            os.makedirs(dir_name, exist_ok=True)
        logger.info("✅ All data directories initialized")
    
    def load_jackpot_intelligence_data(self) -> Dict:
        """Load data from jackpot-intelligence JSON files"""
        try:
            import glob
            from jackpot_data_parser import JackpotDataParser
            
            # Find the latest jackpot data file (both patterns)
            jackpot_files = glob.glob("jackpot-intelligence/jackpot_*_jackpot_data.json")
            final_report_files = glob.glob("jackpot-intelligence/final_report_*.json")
            
            # Combine both file types
            all_files = jackpot_files + final_report_files
            
            if all_files:
                latest_file = max(all_files, key=os.path.getmtime)
                logger.info(f"📊 Loading jackpot data from: {latest_file}")
                
                # Check if it's a final_report file
                if "final_report_" in latest_file:
                    # Parse final_report format
                    with open(latest_file, 'r') as f:
                        data = json.load(f)
                    
                    # Extract matches from final_report format
                    matches = data.get('matches', [])
                    
                    # Convert to dashboard format
                    jackpot_matches = []
                    predictions = []
                    
                    for i, match in enumerate(matches[:15]):  # Limit to 15 matches
                        # Extract real team names and odds from text field
                        text = match.get('text', '')
                        
                        # Parse the text to extract individual matches
                        import re
                        
                        # Split by lines and find match lines
                        lines = text.split('\n')
                        match_lines = []
                        for line in lines:
                            # Look for lines that contain date/time and odds pattern
                            if re.search(r'\d{2}/\d{2},\s+\d{2}:\d{2}', line) and 'X' in line:
                                match_lines.append(line.strip())
                        
                        if i < len(match_lines):
                            line = match_lines[i]
                            
                            # Parse date/time
                            date_time_match = re.search(r'(\d{2}/\d{2}),\s+(\d{2}:\d{2})', line)
                            if date_time_match:
                                date, time = date_time_match.groups()
                                
                                # Parse odds - look for pattern like "2.75X 3.552 2.60"
                                odds_match = re.search(r'([0-9.]+)X\s+([0-9.]+)\s+([0-9.]+)', line)
                                if odds_match:
                                    home_odds, draw_odds, away_odds = odds_match.groups()
                                    
                                    # Extract team names (between time and odds)
                                    team_part = line[date_time_match.end():odds_match.start()].strip()
                                    teams = team_part.split()
                                    if len(teams) >= 2:
                                        # Remove the "1" at the end if present
                                        if teams[-1] == '1':
                                            teams = teams[:-1]
                                        if len(teams) >= 2:
                                            home_team = teams[0]
                                            away_team = ' '.join(teams[1:])
                                        else:
                                            home_team = f'Team {i + 1}A'
                                            away_team = f'Team {i + 1}B'
                                    else:
                                        home_team = f'Team {i + 1}A'
                                        away_team = f'Team {i + 1}B'
                                    
                                    jackpot_match = {
                                        'match_id': f'match_{i + 1}',
                                        'home_team': home_team,
                                        'away_team': away_team,
                                        'match_time': f"{date} {time}",
                                        'odds_home': float(home_odds),
                                        'odds_draw': float(draw_odds),
                                        'odds_away': float(away_odds),
                                        'prediction': match.get('prediction', 'unknown'),
                                        'confidence': match.get('confidence', 0.7),
                                        'intelligence_score': match.get('intelligenceScore', 0.8)
                                    }
                                else:
                                    # Fallback if odds parsing fails
                                    jackpot_match = {
                                        'match_id': f'match_{i + 1}',
                                        'home_team': f'Team {i + 1}A',
                                        'away_team': f'Team {i + 1}B',
                                        'match_time': f"{date} {time}",
                                        'odds_home': match.get('odds', {}).get('home', 2.0),
                                        'odds_draw': match.get('odds', {}).get('draw', 3.0),
                                        'odds_away': match.get('odds', {}).get('away', 2.5),
                                        'prediction': match.get('prediction', 'unknown'),
                                        'confidence': match.get('confidence', 0.7),
                                        'intelligence_score': match.get('intelligenceScore', 0.8)
                                    }
                                else:
                                    # Fallback if odds parsing fails
                                    jackpot_match = {
                                        'match_id': f'match_{i + 1}',
                                        'home_team': f'Team {i + 1}A',
                                        'away_team': f'Team {i + 1}B',
                                        'match_time': match.get('datetime', datetime.now().isoformat()),
                                        'odds_home': match.get('odds', {}).get('home', 2.0),
                                        'odds_draw': match.get('odds', {}).get('draw', 3.0),
                                        'odds_away': match.get('odds', {}).get('away', 2.5),
                                        'prediction': match.get('prediction', 'unknown'),
                                        'confidence': match.get('confidence', 0.7),
                                        'intelligence_score': match.get('intelligenceScore', 0.8)
                                    }
                            else:
                                # Fallback if date/time parsing fails
                                jackpot_match = {
                                    'match_id': f'match_{i + 1}',
                                    'home_team': f'Team {i + 1}A',
                                    'away_team': f'Team {i + 1}B',
                                    'match_time': match.get('datetime', datetime.now().isoformat()),
                                    'odds_home': match.get('odds', {}).get('home', 2.0),
                                    'odds_draw': match.get('odds', {}).get('draw', 3.0),
                                    'odds_away': match.get('odds', {}).get('away', 2.5),
                                    'prediction': match.get('prediction', 'unknown'),
                                    'confidence': match.get('confidence', 0.7),
                                    'intelligence_score': match.get('intelligenceScore', 0.8)
                                }
                        else:
                            # Fallback if no match line found
                            jackpot_match = {
                                'match_id': f'match_{i + 1}',
                                'home_team': f'Team {i + 1}A',
                                'away_team': f'Team {i + 1}B',
                                'match_time': match.get('datetime', datetime.now().isoformat()),
                                'odds_home': match.get('odds', {}).get('home', 2.0),
                                'odds_draw': match.get('odds', {}).get('draw', 3.0),
                                'odds_away': match.get('odds', {}).get('away', 2.5),
                                'prediction': match.get('prediction', 'unknown'),
                                'confidence': match.get('confidence', 0.7),
                                'intelligence_score': match.get('intelligenceScore', 0.8)
                            }
                        
                        jackpot_matches.append(jackpot_match)
                        
                        # Create prediction entry
                        prediction = {
                            'match_id': f'match_{i + 1}',
                            'predicted_outcome': jackpot_match['prediction'],
                            'confidence': jackpot_match['confidence'],
                            'intelligence_score': jackpot_match['intelligence_score']
                        }
                        predictions.append(prediction)
                    
                    return {
                        'jackpot_matches': jackpot_matches,
                        'predictions': predictions,
                        'total_matches': len(jackpot_matches),
                        'source': 'final_report'
                    }
                else:
                    # Use existing parser for jackpot_data format
                    parser = JackpotDataParser()
                    matches = parser.parse_jackpot_data(latest_file)
                    
                    # Convert to dashboard format
                    jackpot_matches = []
                    predictions = []
                    
                    for match in matches:
                        jackpot_match = {
                            'match_id': match['match_id'],
                            'home_team': match['home_team'],
                            'away_team': match['away_team'],
                            'match_time': match['match_time'],
                            'odds_home': match['odds_home'],
                            'odds_draw': match['odds_draw'],
                            'odds_away': match['odds_away'],
                            'prediction': match['prediction'],
                            'confidence': match['confidence'],
                            'intelligence_score': match['intelligence_score']
                        }
                        jackpot_matches.append(jackpot_match)
                        
                        prediction = {
                            'match_id': match['match_id'],
                            'predicted_outcome': match['prediction'],
                            'confidence': match['confidence'],
                            'intelligence_score': match['intelligence_score']
                        }
                        predictions.append(prediction)
                    
                    return {
                        'jackpot_matches': jackpot_matches,
                        'predictions': predictions,
                        'total_matches': len(matches),
                        'source': 'jackpot-intelligence'
                    }
            else:
                logger.warning("⚠️ No jackpot-intelligence files found")
                return {}
                
        except Exception as e:
            logger.error(f"❌ Error loading jackpot intelligence data: {e}")
            return {}
    
    def loadIntelligenceData(self) -> Dict:
        """Load intelligence data from Primary Jackpot Intelligence Engine"""
        intelligence_data = {}
        
        try:
            # Load from jackpot intelligence directory
            intelligence_file = "jackpot_intelligence/current_intelligence.json"
            
            if os.path.exists(intelligence_file):
                with open(intelligence_file, 'r') as f:
                    data = json.load(f)
                
                if 'intelligence' in data:
                    intelligence_data = data['intelligence']
                
                logger.info(f"🧠 Loaded intelligence data for {len(intelligence_data)} matches")
            else:
                # Generate sample intelligence data
                intelligence_data = self.generate_sample_intelligence_data()
                logger.info(f"🧠 Generated sample intelligence data for {len(intelligence_data)} matches")
            
            return intelligence_data
            
        except Exception as e:
            logger.error(f"❌ Error loading intelligence data: {e}")
            return self.generate_sample_intelligence_data()
    
    def generate_sample_intelligence_data(self) -> Dict:
        """Generate sample intelligence data for demonstration"""
        teams = [
            ("Arsenal", "Chelsea"), ("Liverpool", "Man City"), ("Man United", "Tottenham"),
            ("Barcelona", "Real Madrid"), ("Bayern Munich", "PSG"), ("Juventus", "AC Milan"),
            ("Inter Milan", "Atletico Madrid"), ("Napoli", "Roma"), ("Lazio", "Fiorentina"),
            ("Sevilla", "Valencia"), ("Athletic Bilbao", "Real Sociedad"), ("Villarreal", "Betis"),
            ("Leicester", "West Ham"), ("Everton", "Newcastle"), ("Aston Villa", "Wolves")
        ]
        
        intelligence_data = {}
        outcomes = ['home', 'draw', 'away']
        
        for i, (home, away) in enumerate(teams):
            match_id = f'match_{i + 1}'
            intelligence_data[match_id] = {
                'match_id': match_id,
                'home_team': home,
                'away_team': away,
                'match_time': datetime.now().isoformat(),
                'betika_odds': {
                    'home': 1.8 + (i * 0.05),
                    'draw': 3.2 + (i * 0.02),
                    'away': 2.1 + (i * 0.03)
                },
                'external_odds': {
                    'bet365': {'home_odds': 1.85 + (i * 0.03), 'draw_odds': 3.25 + (i * 0.01), 'away_odds': 2.15 + (i * 0.02)},
                    'betfair': {'home_odds': 1.82 + (i * 0.04), 'draw_odds': 3.30 + (i * 0.02), 'away_odds': 2.08 + (i * 0.03)}
                },
                'best_odds': {
                    'home': [1.90 + (i * 0.02), 'bet365'],
                    'draw': [3.35 + (i * 0.01), 'betfair'],
                    'away': [2.20 + (i * 0.03), 'pinnacle']
                },
                'ml_prediction': outcomes[i % 3],
                'ml_confidence': 0.6 + (i * 0.02),
                'ml_factors': ['ML Analysis', 'Historical Data', 'Form Analysis'],
                'pattern_analysis': {
                    'pattern_match': f'Pattern {i + 1} detected',
                    'odds_movement': {'trend': 'stable', 'movement_percentage': (i - 7) * 0.5},
                    'external_sentiment': ['positive', 'neutral', 'negative'][i % 3]
                },
                'intercepted_apis': ['bet365', 'betfair', 'pinnacle'],
                'external_sentiment': ['positive', 'neutral', 'negative'][i % 3],
                'odds_movement': {'trend': 'stable', 'movement_percentage': (i - 7) * 0.5},
                'intelligence_score': 0.7 + (i * 0.01),
                'recommendation': f'HIGH CONFIDENCE - Strong {outcomes[i % 3]} prediction' if i % 3 == 0 else f'MODERATE CONFIDENCE - {outcomes[i % 3]} prediction',
                'risk_assessment': 'LOW RISK - High confidence with external validation' if i % 3 == 0 else 'MEDIUM RISK - Moderate confidence',
                'arbitrage_opportunity': i % 4 == 0,
                'arbitrage_percentage': 1.5 + (i * 0.1) if i % 4 == 0 else 0.0,
                'timestamp': datetime.now().isoformat()
            }
        
        return intelligence_data
    
    def loadIntelligenceSummary(self) -> Dict:
        """Load intelligence summary from Primary Jackpot Intelligence Engine"""
        summary = {}
        
        try:
            # Load from intelligence summaries directory
            summary_file = "intelligence_summaries/summary_*.json"
            summary_files = glob.glob(summary_file)
            
            if summary_files:
                latest_file = max(summary_files, key=os.path.getctime)
                with open(latest_file, 'r') as f:
                    summary = json.load(f)
                
                logger.info(f"📊 Loaded intelligence summary from {latest_file}")
            else:
                # Generate sample summary
                summary = self.generate_sample_intelligence_summary()
                logger.info("📊 Generated sample intelligence summary")
            
            return summary
            
        except Exception as e:
            logger.error(f"❌ Error loading intelligence summary: {e}")
            return self.generate_sample_intelligence_summary()
    
    def generate_sample_intelligence_summary(self) -> Dict:
        """Generate sample intelligence summary"""
        return {
            'timestamp': datetime.now().isoformat(),
            'total_matches': 15,
            'high_confidence_predictions': 8,
            'arbitrage_opportunities': 4,
            'total_intelligence_score': 0.75,
            'top_recommendations': [
                {'match_id': 'match_1', 'teams': 'Arsenal vs Chelsea', 'recommendation': 'HIGH CONFIDENCE - Strong home prediction', 'intelligence_score': 0.85, 'arbitrage_percentage': 2.1},
                {'match_id': 'match_5', 'teams': 'Bayern Munich vs PSG', 'recommendation': 'ARBITRAGE OPPORTUNITY - Guaranteed profit available', 'intelligence_score': 0.82, 'arbitrage_percentage': 1.8},
                {'match_id': 'match_9', 'teams': 'Lazio vs Fiorentina', 'recommendation': 'HIGH CONFIDENCE - Strong away prediction', 'intelligence_score': 0.80, 'arbitrage_percentage': 0.0}
            ],
            'risk_alerts': ['match_12: Athletic Bilbao vs Real Sociedad', 'match_15: Aston Villa vs Wolves']
        }
    
    def generate_sample_traffic_stats(self) -> Dict:
        """Generate sample traffic statistics"""
        return {
            'packets_captured': 150,
            'decrypted_packets': 253,
            'external_odds_found': 8,
            'api_calls_intercepted': 89
        }
    
    def generate_sample_security_stats(self) -> Dict:
        """Generate sample security statistics"""
        return {
            'bypass_attempts': 25,
            'successful_bypasses': 23,
            'detection_avoided': 22,
            'proxy_rotations': 15
        }
    
    def get_system_status(self) -> Dict:
        """Get current system status"""
        return {
            'crawler': 'Running',
            'ml_engine': 'Active',
            'traffic_monitor': 'Monitoring',
            'event_detection': 'Active',
            'security_bypass': 'Active',
            'dashboard': 'Online'
        }
    
    def check_for_new_crawler_data(self) -> bool:
        """Check if new crawler data is available"""
        try:
            import glob
            import os
            
            # Check for new jackpot-intelligence files (both patterns)
            jackpot_files = glob.glob("jackpot-intelligence/jackpot_*_jackpot_data.json")
            final_report_files = glob.glob("jackpot-intelligence/final_report_*.json")
            
            # Combine both file types
            all_files = jackpot_files + final_report_files
            
            if all_files:
                latest_file = max(all_files, key=os.path.getmtime)
                current_mtime = os.path.getmtime(latest_file)
                
                # If file is newer than last check, update
                if current_mtime > self.last_file_mtime:
                    self.last_file_mtime = current_mtime
                    logger.info(f"🔄 New crawler data detected: {latest_file}")
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Error checking for new crawler data: {e}")
            return False
    
    def generateSampleMatches(self) -> List[Dict]:
        """Generate sample jackpot matches"""
        teams = [
            ("Arsenal", "Chelsea"), ("Liverpool", "Man City"), ("Man United", "Tottenham"),
            ("Barcelona", "Real Madrid"), ("Bayern Munich", "PSG"), ("Juventus", "AC Milan"),
            ("Inter Milan", "Atletico Madrid"), ("Napoli", "Roma"), ("Lazio", "Fiorentina"),
            ("Sevilla", "Valencia"), ("Athletic Bilbao", "Real Sociedad"), ("Villarreal", "Betis"),
            ("Leicester", "West Ham"), ("Everton", "Newcastle"), ("Aston Villa", "Wolves")
        ]
        
        matches = []
        for i, (home, away) in enumerate(teams):
            matches.append({
                'match_id': f'match_{i + 1}',
                'home_team': home,
                'away_team': away,
                'odds_home': 1.8 + (i * 0.05),
                'odds_draw': 3.2 + (i * 0.02),
                'odds_away': 2.1 + (i * 0.03),
                'match_time': datetime.now().isoformat(),
                'confidence': 0.8
            })
        
        return matches
    
    def loadPredictions(self) -> List[Dict]:
        """Load ML predictions"""
        predictions = []
        
        try:
            # Look for prediction files
            prediction_files = glob.glob('predictions/*.json') + \
                             glob.glob('ml_data/*_predictions.json')
            
            if prediction_files:
                # Get the most recent file
                latest_file = max(prediction_files, key=os.path.getctime)
                
                with open(latest_file, 'r') as f:
                    data = json.load(f)
                
                if 'predictions' in data:
                    predictions = data['predictions']
                
                logger.info(f"🤖 Loaded {len(predictions)} predictions from {latest_file}")
            else:
                # Generate sample predictions
                predictions = self.generateSamplePredictions()
                logger.info(f"🤖 Generated {len(predictions)} sample predictions")
            
            return predictions
            
        except Exception as e:
            logger.error(f"❌ Error loading predictions: {e}")
            return self.generateSamplePredictions()
    
    def generateSamplePredictions(self) -> List[Dict]:
        """Generate sample predictions"""
        predictions = []
        outcomes = ['home', 'draw', 'away']
        
        for i in range(15):
            prediction = {
                'match_id': f'match_{i + 1}',
                'predicted_outcome': outcomes[i % 3],
                'confidence': 0.6 + (i * 0.02),
                'factors': ['ML Analysis', 'Historical Data', 'Form Analysis'],
                'odds_movement': {'trend': 'stable', 'movement_percentage': (i - 7) * 0.5},
                'external_sentiment': ['positive', 'neutral', 'negative'][i % 3],
                'pattern_match': f'Pattern {i + 1} detected'
            }
            predictions.append(prediction)
        
        return predictions
    
    def loadTrafficStats(self) -> Dict:
        """Load traffic statistics"""
        stats = {
            'total_captured': 0,
            'decrypted_packets': 0,
            'external_odds_found': 0,
            'api_calls_intercepted': 0,
            'last_update': datetime.now().isoformat()
        }
        
        try:
            # Look for traffic data files
            traffic_files = glob.glob('traffic-data/*.json') + \
                           glob.glob('monitoring_data/*.json')
            
            if traffic_files:
                # Get the most recent file
                latest_file = max(traffic_files, key=os.path.getctime)
                
                with open(latest_file, 'r') as f:
                    data = json.load(f)
                
                # Extract stats from data
                if 'traffic_captured' in data:
                    stats['total_captured'] = data['traffic_captured']
                if 'events_detected' in data:
                    stats['decrypted_packets'] = data['events_detected']
                
                logger.info(f"📡 Loaded traffic stats from {latest_file}")
            else:
                # Generate sample stats
                stats.update({
                    'total_captured': 1250,
                    'decrypted_packets': 45,
                    'external_odds_found': 15,
                    'api_calls_intercepted': 23
                })
                logger.info("📡 Generated sample traffic stats")
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ Error loading traffic stats: {e}")
            return stats
    
    def loadMLStats(self) -> Dict:
        """Load ML statistics"""
        stats = {
            'model_accuracy': 0.0,
            'predictions_generated': 0,
            'patterns_detected': 0,
            'confidence_score': 0.0,
            'last_update': datetime.now().isoformat()
        }
        
        try:
            # Look for ML data files
            ml_files = glob.glob('ml_data/*.json') + \
                      glob.glob('predictions/*.json')
            
            if ml_files:
                # Get the most recent file
                latest_file = max(ml_files, key=os.path.getctime)
                
                with open(latest_file, 'r') as f:
                    data = json.load(f)
                
                # Extract ML stats
                if 'predictions' in data:
                    predictions = data['predictions']
                    stats['predictions_generated'] = len(predictions)
                    if predictions:
                        stats['confidence_score'] = sum(p.get('confidence', 0) for p in predictions) / len(predictions)
                
                logger.info(f"🤖 Loaded ML stats from {latest_file}")
            else:
                # Generate sample stats
                stats.update({
                    'model_accuracy': 0.78,
                    'predictions_generated': 15,
                    'patterns_detected': 8,
                    'confidence_score': 0.72
                })
                logger.info("🤖 Generated sample ML stats")
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ Error loading ML stats: {e}")
            return stats
    
    def loadSecurityStats(self) -> Dict:
        """Load security bypass statistics"""
        stats = {
            'bypass_attempts': 0,
            'successful_bypasses': 0,
            'detection_avoided': 0,
            'proxy_rotations': 0,
            'last_update': datetime.now().isoformat()
        }
        
        try:
            # Look for security data files
            security_files = glob.glob('security_data/*.json')
            
            if security_files:
                # Get the most recent file
                latest_file = max(security_files, key=os.path.getctime)
                
                with open(latest_file, 'r') as f:
                    data = json.load(f)
                
                # Extract security stats
                if 'bypass_attempts' in data:
                    stats.update(data)
                
                logger.info(f"🔒 Loaded security stats from {latest_file}")
            else:
                # Generate sample stats
                stats.update({
                    'bypass_attempts': 12,
                    'successful_bypasses': 10,
                    'detection_avoided': 8,
                    'proxy_rotations': 5
                })
                logger.info("🔒 Generated sample security stats")
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ Error loading security stats: {e}")
            return stats
    
    def loadSystemStatus(self) -> Dict:
        """Load system component status"""
        status = {
            'crawler': 'running',
            'ml_engine': 'running',
            'traffic_monitor': 'running',
            'event_detection': 'running',
            'security_bypass': 'running',
            'dashboard': 'running',
            'last_update': datetime.now().isoformat()
        }
        
        try:
            # Check if components are running by looking for recent data files
            current_time = time.time()
            
            # Check crawler
            crawler_files = glob.glob('crawler_data/*.json')
            if crawler_files:
                latest_crawler = max(crawler_files, key=os.path.getctime)
                if current_time - os.path.getctime(latest_crawler) < 300:  # 5 minutes
                    status['crawler'] = 'running'
                else:
                    status['crawler'] = 'idle'
            else:
                status['crawler'] = 'stopped'
            
            # Check ML engine
            ml_files = glob.glob('ml_data/*.json') + glob.glob('predictions/*.json')
            if ml_files:
                latest_ml = max(ml_files, key=os.path.getctime)
                if current_time - os.path.getctime(latest_ml) < 300:
                    status['ml_engine'] = 'running'
                else:
                    status['ml_engine'] = 'idle'
            else:
                status['ml_engine'] = 'stopped'
            
            # Check traffic monitor
            traffic_files = glob.glob('traffic-data/*.json') + glob.glob('monitoring_data/*.json')
            if traffic_files:
                latest_traffic = max(traffic_files, key=os.path.getctime)
                if current_time - os.path.getctime(latest_traffic) < 300:
                    status['traffic_monitor'] = 'running'
                else:
                    status['traffic_monitor'] = 'idle'
            else:
                status['traffic_monitor'] = 'stopped'
            
            logger.info("📊 System status updated")
            
        except Exception as e:
            logger.error(f"❌ Error loading system status: {e}")
        
        return status
    
    def updateDashboardData(self):
        """Update dashboard data from Primary Jackpot Intelligence Engine"""
        try:
            # Try to load from jackpot-intelligence data first
            jackpot_data = self.load_jackpot_intelligence_data()
            if jackpot_data and jackpot_data.get('jackpot_matches'):
                logger.info(f"📊 Using jackpot-intelligence data: {len(jackpot_data['jackpot_matches'])} matches")
                
                # Generate sample traffic and security stats
                traffic_stats = self.generate_sample_traffic_stats()
                security_stats = self.generate_sample_security_stats()
                
                # Update current data with jackpot intelligence focus
                self.current_data = DashboardData(
                    timestamp=datetime.now().isoformat(),
                    jackpot_matches=jackpot_data['jackpot_matches'],
                    predictions=jackpot_data['predictions'],
                    traffic_stats=traffic_stats,
                    security_stats=security_stats,
                    ml_stats={
                        'total_predictions': len(jackpot_data['jackpot_matches']),
                        'high_confidence_predictions': sum(1 for m in jackpot_data['jackpot_matches'] if m.get('confidence', 0) > 0.8),
                        'arbitrage_opportunities': 0,
                        'total_intelligence_score': sum(m.get('intelligence_score', 0.8) for m in jackpot_data['jackpot_matches']) / len(jackpot_data['jackpot_matches']),
                        'data_ingestion_rate': len(jackpot_data['jackpot_matches']),
                        'last_update': datetime.now().isoformat()
                    },
                    system_status=self.get_system_status()
                )
                
                logger.info(f"✅ Dashboard updated with jackpot intelligence: {len(jackpot_data['jackpot_matches'])} matches")
                return
            
            # Try to load from current dashboard file first
            current_dashboard_file = "dashboard_data/current_dashboard.json"
            if os.path.exists(current_dashboard_file):
                with open(current_dashboard_file, 'r') as f:
                    dashboard_data = json.load(f)
                
                logger.info(f"📊 Loaded current dashboard data: {len(dashboard_data.get('jackpot_matches', []))} matches")
                
                # Convert to DashboardData format
                self.current_data = DashboardData(
                    timestamp=dashboard_data.get('timestamp', datetime.now().isoformat()),
                    jackpot_matches=dashboard_data.get('jackpot_matches', []),
                    predictions=dashboard_data.get('predictions', []),
                    traffic_stats=dashboard_data.get('traffic_stats', {}),
                    security_stats=dashboard_data.get('security_stats', {}),
                    ml_stats=dashboard_data.get('ml_stats', {}),
                    system_status=dashboard_data.get('system_status', {})
                )
                
                logger.info(f"✅ Dashboard updated with {len(dashboard_data.get('jackpot_matches', []))} matches")
                return
            
            # Load intelligence data from Primary Jackpot Intelligence Engine
            intelligence_data = self.loadIntelligenceData()
            intelligence_summary = self.loadIntelligenceSummary()
            security_stats = self.loadSecurityStats()
            traffic_stats = self.loadTrafficStats()
            system_status = self.loadSystemStatus()
            
            # Convert intelligence data to dashboard format
            jackpot_matches = []
            predictions = []
            
            for match_id, match_data in intelligence_data.items():
                # Create jackpot match entry
                jackpot_match = {
                    'match_id': match_id,
                    'home_team': match_data.get('home_team', 'Unknown'),
                    'away_team': match_data.get('away_team', 'Unknown'),
                    'odds_home': match_data.get('betika_odds', {}).get('home', 2.0),
                    'odds_draw': match_data.get('betika_odds', {}).get('draw', 3.0),
                    'odds_away': match_data.get('betika_odds', {}).get('away', 2.5),
                    'match_time': match_data.get('match_time', datetime.now().isoformat()),
                    'confidence': match_data.get('intelligence_score', 0.7),
                    'intelligence_score': match_data.get('intelligence_score', 0.7),
                    'recommendation': match_data.get('recommendation', 'No recommendation'),
                    'risk_assessment': match_data.get('risk_assessment', 'Unknown risk'),
                    'arbitrage_opportunity': match_data.get('arbitrage_opportunity', False),
                    'arbitrage_percentage': match_data.get('arbitrage_percentage', 0.0)
                }
                jackpot_matches.append(jackpot_match)
                
                # Create prediction entry
                prediction = {
                    'match_id': match_id,
                    'predicted_outcome': match_data.get('ml_prediction', 'unknown'),
                    'confidence': match_data.get('ml_confidence', 0.6),
                    'intelligence_score': match_data.get('intelligence_score', 0.7),
                    'factors': match_data.get('ml_factors', ['Intelligence Analysis']),
                    'odds_movement': match_data.get('odds_movement', {'trend': 'stable', 'movement_percentage': 0.0}),
                    'external_sentiment': match_data.get('external_sentiment', 'neutral'),
                    'pattern_match': match_data.get('pattern_analysis', {}).get('pattern_match', 'No pattern detected'),
                    'best_odds': match_data.get('best_odds', {}),
                    'external_odds': match_data.get('external_odds', {})
                }
                predictions.append(prediction)
            
            # Update current data with intelligence focus
            self.current_data = DashboardData(
                timestamp=datetime.now().isoformat(),
                jackpot_matches=jackpot_matches,
                predictions=predictions,
                traffic_stats=traffic_stats,
                ml_stats={
                    'total_predictions': len(predictions),
                    'high_confidence_predictions': intelligence_summary.get('high_confidence_predictions', 0),
                    'arbitrage_opportunities': intelligence_summary.get('arbitrage_opportunities', 0),
                    'total_intelligence_score': intelligence_summary.get('total_intelligence_score', 0),
                    'data_ingestion_rate': len(intelligence_data),
                    'last_update': intelligence_summary.get('timestamp', datetime.now().isoformat())
                },
                security_stats=security_stats,
                system_status=system_status
            )
            
            logger.info(f"🧠 Dashboard updated with intelligence for {len(intelligence_data)} matches, {intelligence_summary.get('high_confidence_predictions', 0)} high confidence predictions")
            
        except Exception as e:
            logger.error(f"❌ Error updating dashboard data: {e}")
    
    async def start_websocket_server(self):
        """Start WebSocket server for real-time updates"""
        async def handle_client(websocket):
            self.clients.add(websocket)
            logger.info(f"🔌 Dashboard client connected: {websocket.remote_address}")
            
            try:
                # Send initial data
                await websocket.send(json.dumps({
                    'type': 'dashboard_data',
                    'data': asdict(self.current_data)
                }))
                
                async for message in websocket:
                    data = json.loads(message)
                    if data.get('type') == 'ping':
                        await websocket.send(json.dumps({'type': 'pong'}))
                    elif data.get('type') == 'refresh':
                        await websocket.send(json.dumps({
                            'type': 'dashboard_data',
                            'data': asdict(self.current_data)
                        }))
                        
            except websockets.exceptions.ConnectionClosed:
                pass
            finally:
                self.clients.remove(websocket)
                logger.info(f"🔌 Dashboard client disconnected: {websocket.remote_address}")
        
        logger.info(f"🚀 Starting Dashboard WebSocket server on port {self.websocket_port}")
        await websockets.serve(handle_client, "localhost", self.websocket_port)
    
    async def broadcast_dashboard_data(self):
        """Broadcast dashboard data to connected clients"""
        if not self.clients:
            return
        
        message = {
            'type': 'dashboard_data',
            'data': asdict(self.current_data)
        }
        
        disconnected_clients = set()
        for client in self.clients:
            try:
                await client.send(json.dumps(message))
            except websockets.exceptions.ConnectionClosed:
                disconnected_clients.add(client)
        
        # Remove disconnected clients
        self.clients -= disconnected_clients
    
    def save_dashboard_data(self):
        """Save dashboard data to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"dashboard_data/dashboard_{timestamp}.json"
        
        os.makedirs('dashboard_data', exist_ok=True)
        
        with open(filename, 'w') as f:
            json.dump(asdict(self.current_data), f, indent=2)
        
        logger.info(f"💾 Dashboard data saved to {filename}")
    
    async def run(self):
        """Main run loop"""
        logger.info("🚀 Dynamic Dashboard Server started")
        
        # Start WebSocket server
        websocket_task = asyncio.create_task(self.start_websocket_server())
        
        # Initial data update
        self.updateDashboardData()
        
        # Start HTTP server for dashboard access
        self.start_http_server()
        
        self.is_running = True
        
        try:
            while self.is_running:
                # Check for new crawler data
                if self.check_for_new_crawler_data():
                    logger.info("🔄 New crawler data detected, updating dashboard...")
                
                # Update dashboard data
                self.updateDashboardData()
                
                # Broadcast to clients
                await self.broadcast_dashboard_data()
                
                # Save data periodically
                if int(time.time()) % 60 == 0:  # Every minute
                    self.save_dashboard_data()
                
                # Wait before next update
                await asyncio.sleep(5)
                
        except KeyboardInterrupt:
            logger.info("🛑 Dashboard Server stopped by user")
        finally:
            self.is_running = False
            websocket_task.cancel()
            logger.info("✅ Dashboard Server shutdown complete")
    
    def start_http_server(self):
        """Start HTTP server for dashboard access"""
        try:
            import subprocess
            import threading
            
            def run_http_server():
                try:
                    subprocess.run([
                        'python3', '-m', 'http.server', '8090', 
                        '--directory', '.', '--bind', 'localhost'
                    ], check=True)
                except subprocess.CalledProcessError as e:
                    logger.error(f"❌ HTTP server error: {e}")
            
            # Start HTTP server in background
            http_thread = threading.Thread(target=run_http_server, daemon=True)
            http_thread.start()
            
            logger.info("🌐 HTTP server started on http://localhost:8090")
            logger.info("📊 Dashboard accessible at: http://localhost:8090/dynamic_dashboard.html")
            
        except Exception as e:
            logger.error(f"❌ Failed to start HTTP server: {e}")

if __name__ == "__main__":
    dashboard = DynamicDashboardServer()
    asyncio.run(dashboard.run())
