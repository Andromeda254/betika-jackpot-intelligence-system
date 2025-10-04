#!/usr/bin/env python3
"""
Test script to simulate new crawler data and verify real-time dashboard updates
"""

import json
import time
import os
from datetime import datetime

def create_test_crawler_data():
    """Create a test final_report file to simulate new crawler data"""
    
    # Generate a new timestamp
    timestamp = datetime.now().strftime("%Y-%m-%dT%H-%M-%S-%fZ")
    
    # Create test matches data
    test_matches = []
    teams = [
        ("Arsenal", "Chelsea"), ("Liverpool", "Man City"), ("Man United", "Tottenham"),
        ("Barcelona", "Real Madrid"), ("Bayern Munich", "PSG"), ("Juventus", "AC Milan"),
        ("Inter Milan", "Atletico Madrid"), ("Napoli", "Roma"), ("Lazio", "Fiorentina"),
        ("Sevilla", "Valencia"), ("Athletic Bilbao", "Real Sociedad"), ("Villarreal", "Betis"),
        ("Leicester", "West Ham"), ("Everton", "Newcastle"), ("Aston Villa", "Wolves")
    ]
    
    for i, (home, away) in enumerate(teams):
        match = {
            "homeTeam": home,
            "awayTeam": away,
            "datetime": f"04/10, {9 + i}:30",
            "odds": {
                "home": round(1.5 + (i * 0.1), 2),
                "draw": round(3.0 + (i * 0.05), 2),
                "away": round(2.0 + (i * 0.08), 2)
            },
            "prediction": ["home", "away", "draw"][i % 3],
            "confidence": round(0.6 + (i * 0.02), 2),
            "intelligenceScore": round(0.7 + (i * 0.015), 2),
            "recommendation": f"Strong {['home', 'away', 'draw'][i % 3]} recommendation",
            "riskAssessment": ["Low", "Medium", "High"][i % 3],
            "arbitrageOpportunity": i % 4 == 0,
            "arbitragePercentage": round(0.05 + (i * 0.01), 2) if i % 4 == 0 else 0.0
        }
        test_matches.append(match)
    
    # Create final_report data
    final_report = {
        "sessionId": f"test_session_{timestamp}",
        "timestamp": datetime.now().isoformat(),
        "phase": "Phase 3 - Enhanced Intelligence",
        "targetDate": "04/10/2025",
        "summary": {
            "totalMatches": len(test_matches),
            "trafficEventsCapture": 750 + int(time.time()) % 100,
            "providersDetected": [
                "api.betika.com",
                "live.betika.com",
                "eskimi.com",
                "unknown",
                "bidr.io"
            ],
            "sslKeysLogged": True,
            "targetDateFound": True,
            "dashboardUpdated": True
        },
        "matches": test_matches
    }
    
    # Save to jackpot-intelligence directory
    filename = f"jackpot-intelligence/final_report_{timestamp}.json"
    with open(filename, 'w') as f:
        json.dump(final_report, f, indent=2)
    
    print(f"✅ Created test crawler data: {filename}")
    print(f"📊 Contains {len(test_matches)} matches")
    print(f"🔄 Dashboard should detect this file and update automatically")
    
    return filename

def test_dashboard_update():
    """Test if dashboard detects the new file"""
    print("\n🧪 Testing dashboard update detection...")
    
    # Create test data
    test_file = create_test_crawler_data()
    
    # Wait a moment for file system to update
    time.sleep(2)
    
    # Test dashboard server detection
    try:
        from dynamic_dashboard_server import DynamicDashboardServer
        server = DynamicDashboardServer()
        
        # Check if it detects the new file
        if server.check_for_new_crawler_data():
            print("✅ Dashboard server detected new crawler data")
            
            # Load the data
            data = server.load_jackpot_intelligence_data()
            if data and data.get('jackpot_matches'):
                print(f"✅ Dashboard loaded {len(data['jackpot_matches'])} matches")
                print(f"📊 Source: {data.get('source', 'unknown')}")
                return True
            else:
                print("❌ Dashboard failed to load data")
                return False
        else:
            print("❌ Dashboard server did not detect new crawler data")
            return False
            
    except Exception as e:
        print(f"❌ Error testing dashboard: {e}")
        return False

def test_api_server():
    """Test if API server serves the new data"""
    print("\n🌐 Testing API server...")
    
    try:
        import requests
        response = requests.get('http://localhost:8092/api/jackpot-data', timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API server responding with {len(data.get('jackpot_matches', []))} matches")
            return True
        else:
            print(f"❌ API server error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ API server test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Testing Real-Time Dashboard Updates")
    print("=" * 50)
    
    # Test dashboard update detection
    dashboard_ok = test_dashboard_update()
    
    # Test API server
    api_ok = test_api_server()
    
    # Summary
    print("\n📊 Test Results:")
    print(f"Dashboard Update: {'✅ PASS' if dashboard_ok else '❌ FAIL'}")
    print(f"API Server: {'✅ PASS' if api_ok else '❌ FAIL'}")
    
    if dashboard_ok and api_ok:
        print("\n🎉 All tests passed! Dashboard should update in real-time.")
        print("💡 Check your dashboard browser window for live updates.")
    else:
        print("\n⚠️ Some tests failed. Check the logs for details.")

if __name__ == "__main__":
    main()


