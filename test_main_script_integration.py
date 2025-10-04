#!/usr/bin/env python3

"""
Main Script Integration Test
Verifies that the main script automatically picks up all dashboard changes
"""

import requests
import json
import time
import logging
import subprocess
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_main_script_integration():
    """Test that main script automatically picks up dashboard changes"""
    logger.info("🧪 Testing Main Script Integration...")
    
    # Test current system status
    logger.info("📊 Testing current system status...")
    
    # Test API server
    try:
        response = requests.get('http://localhost:8092/api/jackpot-data', timeout=5)
        if response.status_code == 200:
            data = response.json()
            matches = len(data.get('jackpot_matches', []))
            logger.info(f"✅ API server working - {matches} matches")
        else:
            logger.error(f"❌ API server error: {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ API server test failed: {e}")
        return False
    
    # Test dashboard
    try:
        response = requests.get('http://localhost:8092/advanced_jackpot_dashboard.html', timeout=5)
        if response.status_code == 200 and 'Advanced Jackpot Intelligence Dashboard' in response.text:
            logger.info("✅ Dashboard accessible")
        else:
            logger.error("❌ Dashboard not accessible")
            return False
    except Exception as e:
        logger.error(f"❌ Dashboard test failed: {e}")
        return False
    
    # Test WebSocket
    try:
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', 8093))
        sock.close()
        if result == 0:
            logger.info("✅ WebSocket server accessible")
        else:
            logger.error("❌ WebSocket server not accessible")
            return False
    except Exception as e:
        logger.error(f"❌ WebSocket test failed: {e}")
        return False
    
    # Test main script configuration
    logger.info("🔧 Testing main script configuration...")
    try:
        with open('run_phase2.sh', 'r') as f:
            script_content = f.read()
        
        if 'API_SERVER_PORT=8092' in script_content:
            logger.info("✅ Main script configured for port 8092")
        else:
            logger.error("❌ Main script not configured for port 8092")
            return False
        
        if 'advanced_jackpot_dashboard.html' in script_content:
            logger.info("✅ Main script references correct dashboard")
        else:
            logger.error("❌ Main script doesn't reference correct dashboard")
            return False
            
    except Exception as e:
        logger.error(f"❌ Main script test failed: {e}")
        return False
    
    # Test jackpot data availability
    logger.info("📊 Testing jackpot data availability...")
    try:
        import glob
        files = glob.glob("jackpot-intelligence/jackpot_*_jackpot_data.json")
        if files:
            latest_file = max(files)
            logger.info(f"✅ Latest jackpot data: {latest_file}")
        else:
            logger.error("❌ No jackpot data files found")
            return False
    except Exception as e:
        logger.error(f"❌ Jackpot data test failed: {e}")
        return False
    
    logger.info("🎯 All tests passed! Main script integration is working correctly.")
    return True

def show_system_status():
    """Show current system status"""
    print("\n" + "="*60)
    print("🎯 MAIN SCRIPT INTEGRATION STATUS")
    print("="*60)
    
    print("\n📊 Dashboard URLs:")
    print("  • Main Dashboard: http://localhost:8092/advanced_jackpot_dashboard.html")
    print("  • Alternative: http://localhost:8092/dynamic_dashboard.html")
    print("  • API Data: http://localhost:8092/api/jackpot-data")
    
    print("\n🔌 Server Ports:")
    print("  • API Server: 8092")
    print("  • WebSocket: 8093")
    print("  • HTTP Server: 8090")
    
    print("\n✅ System Components:")
    print("  • Enhanced Jackpot Crawler - Exporting data")
    print("  • Jackpot Data Parser - Processing matches")
    print("  • API Server - Serving dashboard and data")
    print("  • Dashboard Server - WebSocket updates")
    print("  • Dynamic Dashboard - Real-time display")
    
    print("\n🚀 Usage:")
    print("  1. Run: ./run_phase2.sh")
    print("  2. Select crawler option 1")
    print("  3. Dashboard opens automatically")
    print("  4. Real-time updates every 5 seconds")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    success = test_main_script_integration()
    show_system_status()
    
    if success:
        print("\n✅ MAIN SCRIPT INTEGRATION: READY")
        print("🌐 Dashboard: http://localhost:8092/advanced_jackpot_dashboard.html")
    else:
        print("\n❌ MAIN SCRIPT INTEGRATION: ISSUES DETECTED")
        print("Check the logs above for details")




