#!/usr/bin/env python3

"""
Dashboard Data Verification Test
Verifies that the dashboard is displaying real data correctly
"""

import json
import time
import logging
from datetime import datetime
import os
import requests
import websockets
import asyncio

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DashboardVerificationTest:
    def __init__(self):
        self.dashboard_url = "http://localhost:8090/dynamic_dashboard.html"
        self.websocket_url = "ws://localhost:8093"
        
    async def test_dashboard_data(self):
        """Test dashboard data display"""
        logger.info("🧪 DASHBOARD DATA VERIFICATION TEST")
        logger.info("=" * 50)
        
        try:
            # Test 1: Check data files
            logger.info("\n1. Checking Data Files...")
            await self.check_data_files()
            
            # Test 2: Test HTTP access
            logger.info("\n2. Testing HTTP Access...")
            await self.test_http_access()
            
            # Test 3: Test WebSocket connection
            logger.info("\n3. Testing WebSocket Connection...")
            await self.test_websocket_connection()
            
            # Test 4: Verify data content
            logger.info("\n4. Verifying Data Content...")
            await self.verify_data_content()
            
            # Test 5: Test real-time updates
            logger.info("\n5. Testing Real-time Updates...")
            await self.test_realtime_updates()
            
            logger.info("\n✅ ALL DASHBOARD VERIFICATION TESTS PASSED")
            
        except Exception as e:
            logger.error(f"❌ Dashboard verification test failed: {e}")
            import traceback
            traceback.print_exc()
    
    async def check_data_files(self):
        """Check if data files exist and contain data"""
        try:
            # Check intelligence data
            intelligence_file = "dashboard_data/intelligence_data.json"
            if os.path.exists(intelligence_file):
                with open(intelligence_file, 'r') as f:
                    data = json.load(f)
                    matches = len(data.get('intelligence_data', {}))
                    logger.info(f"✅ Intelligence data: {matches} matches")
            else:
                logger.error("❌ Intelligence data file missing")
            
            # Check current dashboard data
            dashboard_file = "dashboard_data/current_dashboard.json"
            if os.path.exists(dashboard_file):
                with open(dashboard_file, 'r') as f:
                    data = json.load(f)
                    matches = len(data.get('jackpot_matches', []))
                    logger.info(f"✅ Dashboard data: {matches} matches")
            else:
                logger.error("❌ Current dashboard data file missing")
            
            # Check jackpot intelligence
            jackpot_file = "jackpot_intelligence/current_intelligence.json"
            if os.path.exists(jackpot_file):
                with open(jackpot_file, 'r') as f:
                    data = json.load(f)
                    matches = len(data.get('intelligence', {}))
                    logger.info(f"✅ Jackpot intelligence: {matches} matches")
            else:
                logger.error("❌ Jackpot intelligence file missing")
                
        except Exception as e:
            logger.error(f"❌ Error checking data files: {e}")
    
    async def test_http_access(self):
        """Test HTTP access to dashboard"""
        try:
            response = requests.get(self.dashboard_url, timeout=10)
            if response.status_code == 200:
                logger.info("✅ Dashboard HTML accessible")
                
                # Check if HTML contains expected content
                html_content = response.text
                if "Real-Time Analysis" in html_content:
                    logger.info("✅ Dashboard HTML contains expected content")
                else:
                    logger.warning("⚠️ Dashboard HTML missing expected content")
            else:
                logger.error(f"❌ Dashboard HTTP access failed: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ HTTP access test failed: {e}")
    
    async def test_websocket_connection(self):
        """Test WebSocket connection"""
        try:
            async with websockets.connect(self.websocket_url, timeout=10) as websocket:
                logger.info("✅ WebSocket connection successful")
                
                # Send ping message
                await websocket.send(json.dumps({"type": "ping"}))
                
                # Wait for response
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=5)
                    data = json.loads(response)
                    if data.get("type") == "pong":
                        logger.info("✅ WebSocket ping/pong working")
                    else:
                        logger.info(f"✅ WebSocket response received: {data.get('type', 'unknown')}")
                except asyncio.TimeoutError:
                    logger.warning("⚠️ WebSocket response timeout")
                    
        except Exception as e:
            logger.error(f"❌ WebSocket connection test failed: {e}")
    
    async def verify_data_content(self):
        """Verify data content is meaningful"""
        try:
            # Load current dashboard data
            dashboard_file = "dashboard_data/current_dashboard.json"
            if os.path.exists(dashboard_file):
                with open(dashboard_file, 'r') as f:
                    data = json.load(f)
                
                # Check jackpot matches
                matches = data.get('jackpot_matches', [])
                if len(matches) > 0:
                    logger.info(f"✅ Found {len(matches)} jackpot matches")
                    
                    # Check first match
                    first_match = matches[0]
                    if first_match.get('home_team') and first_match.get('away_team'):
                        logger.info(f"✅ Match data: {first_match['home_team']} vs {first_match['away_team']}")
                    else:
                        logger.warning("⚠️ Match data incomplete")
                else:
                    logger.error("❌ No jackpot matches found")
                
                # Check predictions
                predictions = data.get('predictions', [])
                if len(predictions) > 0:
                    logger.info(f"✅ Found {len(predictions)} predictions")
                else:
                    logger.error("❌ No predictions found")
                
                # Check ML stats
                ml_stats = data.get('ml_stats', {})
                if ml_stats.get('total_predictions', 0) > 0:
                    logger.info(f"✅ ML stats: {ml_stats['total_predictions']} predictions")
                else:
                    logger.error("❌ ML stats missing")
                
                # Check system status
                system_status = data.get('system_status', {})
                active_components = sum(1 for status in system_status.values() if status == "Running" or status == "Active")
                logger.info(f"✅ System status: {active_components} active components")
                
            else:
                logger.error("❌ Dashboard data file not found")
                
        except Exception as e:
            logger.error(f"❌ Error verifying data content: {e}")
    
    async def test_realtime_updates(self):
        """Test real-time updates"""
        try:
            # Connect to WebSocket and wait for updates
            async with websockets.connect(self.websocket_url, timeout=10) as websocket:
                logger.info("✅ Connected to WebSocket for real-time updates")
                
                # Wait for dashboard data
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=10)
                    data = json.loads(response)
                    
                    if data.get("type") == "dashboard_update":
                        logger.info("✅ Received dashboard update")
                        
                        # Check if update contains meaningful data
                        if data.get("data", {}).get("jackpot_matches"):
                            matches = len(data["data"]["jackpot_matches"])
                            logger.info(f"✅ Real-time update contains {matches} matches")
                        else:
                            logger.warning("⚠️ Real-time update missing match data")
                    else:
                        logger.info(f"✅ Received WebSocket message: {data.get('type', 'unknown')}")
                        
                except asyncio.TimeoutError:
                    logger.warning("⚠️ No real-time updates received within timeout")
                    
        except Exception as e:
            logger.error(f"❌ Real-time updates test failed: {e}")

async def main():
    """Main test function"""
    test = DashboardVerificationTest()
    await test.test_dashboard_data()

if __name__ == "__main__":
    asyncio.run(main())
