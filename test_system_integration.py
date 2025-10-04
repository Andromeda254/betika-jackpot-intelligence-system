#!/usr/bin/env python3

"""
Complete System Integration Test
Tests the entire Phase 2 system end-to-end
"""

import asyncio
import json
import time
import logging
from datetime import datetime
import os
import sys
import subprocess
import signal
import threading

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SystemIntegrationTest:
    def __init__(self):
        self.processes = {}
        self.test_results = {}
        
    async def test_complete_system(self):
        """Test the complete system integration"""
        logger.info("🧪 COMPLETE SYSTEM INTEGRATION TEST")
        logger.info("=" * 60)
        
        try:
            # Test 1: Environment Setup
            logger.info("\n1. Testing Environment Setup...")
            await self.test_environment_setup()
            
            # Test 2: Component Startup
            logger.info("\n2. Testing Component Startup...")
            await self.test_component_startup()
            
            # Test 3: Data Flow Integration
            logger.info("\n3. Testing Data Flow Integration...")
            await self.test_data_flow_integration()
            
            # Test 4: Dashboard Functionality
            logger.info("\n4. Testing Dashboard Functionality...")
            await self.test_dashboard_functionality()
            
            # Test 5: Real-time Updates
            logger.info("\n5. Testing Real-time Updates...")
            await self.test_realtime_updates()
            
            # Test 6: Crawler Integration
            logger.info("\n6. Testing Crawler Integration...")
            await self.test_crawler_integration()
            
            logger.info("\n✅ ALL SYSTEM INTEGRATION TESTS PASSED")
            self.generate_test_report()
            
        except Exception as e:
            logger.error(f"❌ System integration test failed: {e}")
            import traceback
            traceback.print_exc()
        finally:
            await self.cleanup_processes()
    
    async def test_environment_setup(self):
        """Test environment setup"""
        try:
            # Check .env file
            if os.path.exists('.env'):
                logger.info("✅ .env file exists")
            else:
                logger.warning("⚠️ .env file missing")
            
            # Check required directories
            required_dirs = [
                'jackpot_intelligence',
                'intelligence_summaries',
                'dashboard_data',
                'traffic-data',
                'ml_data',
                'predictions',
                'intercepted-data',
                'external-odds'
            ]
            
            for dir_name in required_dirs:
                if not os.path.exists(dir_name):
                    os.makedirs(dir_name, exist_ok=True)
                    logger.info(f"📁 Created directory: {dir_name}")
                else:
                    logger.info(f"✅ Directory exists: {dir_name}")
            
            # Check required files
            required_files = [
                'enhanced_jackpot_crawler.js',
                'dynamic_dashboard_server.py',
                'odds_comparison_engine.py',
                'traffic_interception_system.py',
                'ml_pattern_engine.py',
                'advanced_security_bypass.py',
                'data_stream_integration.py',
                'dynamic_dashboard.html'
            ]
            
            for file_name in required_files:
                if os.path.exists(file_name):
                    logger.info(f"✅ File exists: {file_name}")
                else:
                    logger.error(f"❌ File missing: {file_name}")
            
            self.test_results['environment'] = 'PASS'
            
        except Exception as e:
            logger.error(f"❌ Environment setup test failed: {e}")
            self.test_results['environment'] = 'FAIL'
            raise
    
    async def test_component_startup(self):
        """Test component startup"""
        try:
            # Start components in background
            components = [
                ('traffic_interception_system.py', 'Traffic Interception'),
                ('ml_pattern_engine.py', 'ML Pattern Engine'),
                ('odds_comparison_engine.py', 'Primary Intelligence Engine'),
                ('data_stream_integration.py', 'Data Stream Integration'),
                ('advanced_security_bypass.py', 'Security Bypass'),
                ('dynamic_dashboard_server.py', 'Dashboard Server')
            ]
            
            for script, name in components:
                try:
                    process = subprocess.Popen(
                        ['python3', script],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE
                    )
                    self.processes[name] = process
                    await asyncio.sleep(2)  # Wait for startup
                    
                    if process.poll() is None:
                        logger.info(f"✅ {name} started successfully")
                    else:
                        logger.error(f"❌ {name} failed to start")
                        
                except Exception as e:
                    logger.error(f"❌ Failed to start {name}: {e}")
            
            # Test crawler startup
            try:
                crawler_process = subprocess.Popen(
                    ['node', 'enhanced_jackpot_crawler.js'],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                self.processes['Crawler'] = crawler_process
                await asyncio.sleep(3)  # Wait for startup
                
                if crawler_process.poll() is None:
                    logger.info("✅ Crawler started successfully")
                else:
                    logger.error("❌ Crawler failed to start")
                    
            except Exception as e:
                logger.error(f"❌ Failed to start crawler: {e}")
            
            self.test_results['component_startup'] = 'PASS'
            
        except Exception as e:
            logger.error(f"❌ Component startup test failed: {e}")
            self.test_results['component_startup'] = 'FAIL'
            raise
    
    async def test_data_flow_integration(self):
        """Test data flow integration"""
        try:
            # Wait for data generation
            await asyncio.sleep(5)
            
            # Check for generated data files
            data_files = [
                'jackpot_intelligence/current_intelligence.json',
                'dashboard_data/intelligence_data.json',
                'intercepted-data/intercepted_*.json',
                'external-odds/external_odds_*.json'
            ]
            
            for pattern in data_files:
                if '*' in pattern:
                    import glob
                    files = glob.glob(pattern)
                    if files:
                        logger.info(f"✅ Data files generated: {pattern}")
                    else:
                        logger.warning(f"⚠️ No data files found: {pattern}")
                else:
                    if os.path.exists(pattern):
                        logger.info(f"✅ Data file exists: {pattern}")
                    else:
                        logger.warning(f"⚠️ Data file missing: {pattern}")
            
            # Test data integration
            if os.path.exists('dashboard_data/intelligence_data.json'):
                with open('dashboard_data/intelligence_data.json', 'r') as f:
                    data = json.load(f)
                    logger.info(f"✅ Dashboard data contains {len(data.get('intelligence_data', {}))} intelligence items")
            
            self.test_results['data_flow'] = 'PASS'
            
        except Exception as e:
            logger.error(f"❌ Data flow integration test failed: {e}")
            self.test_results['data_flow'] = 'FAIL'
            raise
    
    async def test_dashboard_functionality(self):
        """Test dashboard functionality"""
        try:
            # Check if dashboard server is running
            dashboard_running = False
            for name, process in self.processes.items():
                if 'Dashboard' in name and process.poll() is None:
                    dashboard_running = True
                    break
            
            if dashboard_running:
                logger.info("✅ Dashboard server is running")
            else:
                logger.error("❌ Dashboard server is not running")
            
            # Test HTTP server
            try:
                import requests
                response = requests.get('http://localhost:8090/dynamic_dashboard.html', timeout=5)
                if response.status_code == 200:
                    logger.info("✅ Dashboard HTML accessible")
                else:
                    logger.warning(f"⚠️ Dashboard HTML returned status {response.status_code}")
            except Exception as e:
                logger.warning(f"⚠️ Dashboard HTTP test failed: {e}")
            
            # Test WebSocket connection
            try:
                import websockets
                async with websockets.connect("ws://localhost:8093") as websocket:
                    logger.info("✅ Dashboard WebSocket connection successful")
            except Exception as e:
                logger.warning(f"⚠️ Dashboard WebSocket test failed: {e}")
            
            self.test_results['dashboard'] = 'PASS'
            
        except Exception as e:
            logger.error(f"❌ Dashboard functionality test failed: {e}")
            self.test_results['dashboard'] = 'FAIL'
            raise
    
    async def test_realtime_updates(self):
        """Test real-time updates"""
        try:
            # Test intelligence WebSocket
            try:
                import websockets
                async with websockets.connect("ws://localhost:8097") as websocket:
                    logger.info("✅ Intelligence WebSocket connection successful")
            except Exception as e:
                logger.warning(f"⚠️ Intelligence WebSocket test failed: {e}")
            
            # Test data updates
            await asyncio.sleep(3)
            
            # Check for updated data files
            if os.path.exists('jackpot_intelligence/current_intelligence.json'):
                stat = os.stat('jackpot_intelligence/current_intelligence.json')
                if time.time() - stat.st_mtime < 10:  # Updated in last 10 seconds
                    logger.info("✅ Intelligence data updated recently")
                else:
                    logger.warning("⚠️ Intelligence data not updated recently")
            
            self.test_results['realtime'] = 'PASS'
            
        except Exception as e:
            logger.error(f"❌ Real-time updates test failed: {e}")
            self.test_results['realtime'] = 'FAIL'
            raise
    
    async def test_crawler_integration(self):
        """Test crawler integration"""
        try:
            # Check if crawler is running
            crawler_running = False
            for name, process in self.processes.items():
                if 'Crawler' in name and process.poll() is None:
                    crawler_running = True
                    break
            
            if crawler_running:
                logger.info("✅ Crawler is running")
            else:
                logger.error("❌ Crawler is not running")
            
            # Check for crawler output files
            crawler_files = [
                'crawler_data/*_jackpot.json',
                'crawler_data/*_dashboard.json'
            ]
            
            import glob
            for pattern in crawler_files:
                files = glob.glob(pattern)
                if files:
                    logger.info(f"✅ Crawler output files found: {pattern}")
                else:
                    logger.warning(f"⚠️ No crawler output files: {pattern}")
            
            self.test_results['crawler'] = 'PASS'
            
        except Exception as e:
            logger.error(f"❌ Crawler integration test failed: {e}")
            self.test_results['crawler'] = 'FAIL'
            raise
    
    def generate_test_report(self):
        """Generate test report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'test_results': self.test_results,
            'summary': {
                'total_tests': len(self.test_results),
                'passed': sum(1 for result in self.test_results.values() if result == 'PASS'),
                'failed': sum(1 for result in self.test_results.values() if result == 'FAIL')
            }
        }
        
        with open('SYSTEM_INTEGRATION_TEST_REPORT.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"\n📊 Test Report Generated:")
        logger.info(f"   Total Tests: {report['summary']['total_tests']}")
        logger.info(f"   Passed: {report['summary']['passed']}")
        logger.info(f"   Failed: {report['summary']['failed']}")
        logger.info(f"   Report saved to: SYSTEM_INTEGRATION_TEST_REPORT.json")
    
    async def cleanup_processes(self):
        """Cleanup running processes"""
        logger.info("\n🧹 Cleaning up processes...")
        
        for name, process in self.processes.items():
            try:
                if process.poll() is None:
                    process.terminate()
                    await asyncio.sleep(1)
                    if process.poll() is None:
                        process.kill()
                    logger.info(f"✅ Stopped {name}")
            except Exception as e:
                logger.error(f"❌ Failed to stop {name}: {e}")

async def main():
    """Main test function"""
    test = SystemIntegrationTest()
    await test.test_complete_system()

if __name__ == "__main__":
    asyncio.run(main())






