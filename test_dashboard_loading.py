#!/usr/bin/env python3

"""
Test Dashboard Loading
Verifies that the dashboard loads correctly with the proper format
"""

import requests
import json
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_dashboard_system():
    """Test the complete dashboard system"""
    logger.info("🧪 Testing Dashboard System...")
    
    # Test API server
    try:
        logger.info("📊 Testing API server...")
        response = requests.get('http://localhost:8092/api/jackpot-data', timeout=10)
        if response.status_code == 200:
            data = response.json()
            matches = len(data.get('jackpot_matches', []))
            logger.info(f"✅ API server working - {matches} matches returned")
        else:
            logger.error(f"❌ API server error: {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ API server test failed: {e}")
        return False
    
    # Test dashboard HTML
    try:
        logger.info("🌐 Testing dashboard HTML...")
        response = requests.get('http://localhost:8092/advanced_jackpot_dashboard.html', timeout=10)
        if response.status_code == 200:
            content = response.text
            if 'Advanced Jackpot Intelligence Dashboard' in content:
                logger.info("✅ Dashboard HTML loaded correctly")
            else:
                logger.error("❌ Dashboard HTML missing expected content")
                return False
        else:
            logger.error(f"❌ Dashboard HTML error: {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ Dashboard HTML test failed: {e}")
        return False
    
    # Test WebSocket server (basic check)
    try:
        logger.info("🔌 Testing WebSocket server...")
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', 8093))
        sock.close()
        if result == 0:
            logger.info("✅ WebSocket server is listening")
        else:
            logger.error("❌ WebSocket server not accessible")
            return False
    except Exception as e:
        logger.error(f"❌ WebSocket test failed: {e}")
        return False
    
    logger.info("🎯 All tests passed! Dashboard system is working correctly.")
    logger.info("📊 Dashboard URL: http://localhost:8092/advanced_jackpot_dashboard.html")
    logger.info("🔗 API URL: http://localhost:8092/api/jackpot-data")
    return True

if __name__ == "__main__":
    success = test_dashboard_system()
    if success:
        print("\n✅ Dashboard system is ready!")
        print("🌐 Open: http://localhost:8092/advanced_jackpot_dashboard.html")
    else:
        print("\n❌ Dashboard system has issues - check logs above")




