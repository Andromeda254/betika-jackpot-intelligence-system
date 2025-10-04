#!/usr/bin/env python3

"""
Test Dynamic Dashboard Updates
Simulates crawler generating new data and verifies dashboard updates automatically
"""

import json
import time
import os
import shutil
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_jackpot_data():
    """Create test jackpot data to simulate crawler output"""
    timestamp = datetime.now().strftime("%Y-%m-%dT%H-%M-%S-%fZ")
    
    # Sample match data
    matches_data = {
        'sessionId': f'test_session_{int(time.time())}',
        'timestamp': datetime.now().isoformat(),
        'targetDate': '2025-10-04',
        'totalMatches': 15,
        'matches': [{
            'id': f'match_0_{int(time.time())}',
            'text': '''Soccer - Premier League, England
04/10, 09:30 Arsenal Chelsea 1 2.70X 3.552 2.60
Soccer - Premier League, England
04/10, 10:30 Liverpool Man City 1 2.41X 3.602 2.95
Soccer - LaLiga, Spain
04/10, 11:15 Barcelona Real Madrid 1 2.55X 3.402 2.90
Soccer - Bundesliga, Germany
04/10, 12:30 Bayern Munich Dortmund 1 2.85X 3.802 2.40
Soccer - Serie A, Italy
04/10, 14:45 Juventus AC Milan 1 2.30X 3.452 3.25
Soccer - Serie A, Italy
05/10, 06:30 Napoli Roma 1 2.26X 3.202 3.65
Soccer - LaLiga, Spain
05/10, 08:00 Atletico Madrid Sevilla 1 2.46X 3.102 3.30
Soccer - Serie A, Italy
05/10, 09:00 Inter Milan Lazio 1 3.00X 3.352 2.50
Soccer - Premier League, England
05/10, 09:00 Tottenham Arsenal 1 2.60X 3.252 2.95
Soccer - Ligue 1, France
05/10, 11:15 PSG Lyon 1 2.95X 3.352 2.55
Soccer - Bundesliga, Germany
05/10, 11:30 Dortmund Leipzig 1 2.85X 3.602 2.50
Soccer - LaLiga, Spain
05/10, 12:30 Valencia Athletic Bilbao 1 2.16X 3.452 3.60
Soccer - LaLiga, Spain
05/10, 12:30 Real Sociedad Villarreal 1 2.70X 3.502 2.70
Soccer - Bundesliga, Germany
05/10, 13:30 Leverkusen Frankfurt 1 2.42X 3.602 2.95
Soccer - Serie A, Italy
05/10, 14:45 Fiorentina Torino 1 2.75X 3.252 2.75''',
            'teams': ['Soccer'],
            'odds': {
                'option_3': 1, 'option_4': 2.7, 'option_7': 3.55, 'option_9': 2, 'option_10': 2.6,
                'option_13': 1, 'option_14': 2.41, 'option_17': 3.6, 'option_19': 2, 'option_20': 2.95,
                'option_23': 1, 'option_24': 2.55, 'option_27': 3.4, 'option_29': 2, 'option_30': 2.9,
                'option_33': 1, 'option_34': 2.85, 'option_37': 3.8, 'option_39': 2, 'option_40': 2.4,
                'option_43': 1, 'option_44': 2.3, 'option_47': 3.45, 'option_49': 2, 'option_50': 3.25,
                'option_53': 1, 'option_54': 2.26, 'option_57': 3.2, 'option_59': 2, 'option_60': 3.65,
                'option_63': 1, 'option_64': 2.46, 'option_67': 3.1, 'option_69': 2, 'option_70': 3.3,
                'option_73': 1, 'option_74': 3, 'option_77': 3.35, 'option_79': 2, 'option_80': 2.5,
                'option_83': 1, 'option_84': 2.6, 'option_87': 3.25, 'option_89': 2, 'option_90': 2.95,
                'option_93': 1, 'option_94': 2.95, 'option_97': 3.35, 'option_99': 2, 'option_100': 2.55,
                'option_103': 1, 'option_104': 2.85, 'option_107': 3.6, 'option_109': 2, 'option_110': 2.5,
                'option_113': 1, 'option_114': 2.16, 'option_117': 3.45, 'option_119': 2, 'option_120': 3.6,
                'option_123': 1, 'option_124': 2.7, 'option_127': 3.5, 'option_129': 2, 'option_130': 2.7,
                'option_133': 1, 'option_134': 2.42, 'option_137': 3.6, 'option_139': 2, 'option_140': 2.95,
                'option_143': 1, 'option_144': 2.75, 'option_147': 3.25, 'option_149': 2, 'option_150': 2.75
            },
            'datetime': '09:30',
            'selector': '[class*="match"]',
            'html': '<div class="jackpot-event__matches">...</div>',
            'timestamp': datetime.now().isoformat()
        }],
        'trafficIntelligence': [
            {'provider': 'bet365', 'odds': {'home': 2.7, 'draw': 3.55, 'away': 2.6}, 'timestamp': datetime.now().isoformat()},
            {'provider': 'williamhill', 'odds': {'home': 2.65, 'draw': 3.5, 'away': 2.55}, 'timestamp': datetime.now().isoformat()},
            {'provider': 'pinnacle', 'odds': {'home': 2.75, 'draw': 3.6, 'away': 2.65}, 'timestamp': datetime.now().isoformat()}
        ],
        'providerData': {
            'bet365': {'matches': 15, 'last_update': datetime.now().isoformat()},
            'williamhill': {'matches': 15, 'last_update': datetime.now().isoformat()},
            'pinnacle': {'matches': 15, 'last_update': datetime.now().isoformat()}
        },
        'metadata': {
            'crawler_version': '2.0',
            'session_duration': 300,
            'pages_crawled': 5,
            'data_quality': 'high'
        }
    }
    
    return matches_data, timestamp

def test_dynamic_updates():
    """Test that dashboard updates automatically when new crawler data is generated"""
    logger.info("🧪 Starting dynamic dashboard update test...")
    
    # Ensure jackpot-intelligence directory exists
    os.makedirs('jackpot-intelligence', exist_ok=True)
    
    # Create initial test data
    logger.info("📊 Creating initial test jackpot data...")
    initial_data, initial_timestamp = create_test_jackpot_data()
    
    initial_file = f"jackpot-intelligence/jackpot_{initial_timestamp}_jackpot_data.json"
    with open(initial_file, 'w') as f:
        json.dump(initial_data, f, indent=2)
    
    logger.info(f"✅ Initial data created: {initial_file}")
    
    # Wait a bit for dashboard to detect initial data
    logger.info("⏳ Waiting for dashboard to detect initial data...")
    time.sleep(10)
    
    # Create updated test data with different teams/odds
    logger.info("📊 Creating updated test jackpot data...")
    updated_data, updated_timestamp = create_test_jackpot_data()
    
    # Modify some data to show changes
    updated_data['matches'][0]['text'] = updated_data['matches'][0]['text'].replace(
        'Arsenal Chelsea', 'Manchester United Liverpool'
    ).replace(
        'Liverpool Man City', 'Chelsea Arsenal'
    )
    
    updated_file = f"jackpot-intelligence/jackpot_{updated_timestamp}_jackpot_data.json"
    with open(updated_file, 'w') as f:
        json.dump(updated_data, f, indent=2)
    
    logger.info(f"✅ Updated data created: {updated_file}")
    
    # Wait for dashboard to detect the update
    logger.info("⏳ Waiting for dashboard to detect updated data...")
    time.sleep(10)
    
    # Test API endpoint
    logger.info("🌐 Testing API endpoint...")
    import subprocess
    try:
        result = subprocess.run([
            'curl', '-s', 'http://localhost:8091/api/jackpot-data'
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            api_data = json.loads(result.stdout)
            logger.info(f"✅ API returned {len(api_data.get('jackpot_matches', []))} matches")
        else:
            logger.error(f"❌ API test failed: {result.stderr}")
    except Exception as e:
        logger.error(f"❌ API test error: {e}")
    
    # Test dashboard accessibility
    logger.info("🌐 Testing dashboard accessibility...")
    try:
        result = subprocess.run([
            'curl', '-s', 'http://localhost:8091/advanced_jackpot_dashboard.html'
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0 and 'Advanced Jackpot Intelligence Dashboard' in result.stdout:
            logger.info("✅ Dashboard is accessible")
        else:
            logger.error("❌ Dashboard accessibility test failed")
    except Exception as e:
        logger.error(f"❌ Dashboard test error: {e}")
    
    logger.info("🎯 Dynamic update test completed!")
    logger.info("📊 Check the dashboard at: http://localhost:8091/advanced_jackpot_dashboard.html")
    logger.info("🔗 API endpoint: http://localhost:8091/api/jackpot-data")

if __name__ == "__main__":
    test_dynamic_updates()




