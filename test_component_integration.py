#!/usr/bin/env python3

"""
Component Integration Test
Tests the integration between traffic_interception, ml_pattern_engine, and odds_comparison
"""

import asyncio
import json
import time
import logging
from datetime import datetime
import os
import sys
import glob

# Add current directory to path
sys.path.append('.')

from traffic_interception_system import TrafficInterceptionSystem
from ml_pattern_engine import PatternAnalysisEngine
from odds_comparison_engine import PrimaryJackpotIntelligenceEngine
from dynamic_dashboard_server import DynamicDashboardServer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ComponentIntegrationTest:
    def __init__(self):
        self.traffic_system = None
        self.ml_engine = None
        self.intelligence_engine = None
        self.dashboard_server = None
        
    async def test_component_integration(self):
        """Test integration between all components"""
        logger.info("🧪 COMPONENT INTEGRATION TEST")
        logger.info("=" * 50)
        
        try:
            # Test 1: Initialize all components
            logger.info("\n1. Testing Component Initialization...")
            await self.initialize_components()
            
            # Test 2: Test data flow between components
            logger.info("\n2. Testing Data Flow Between Components...")
            await self.test_data_flow()
            
            # Test 3: Test dashboard integration
            logger.info("\n3. Testing Dashboard Integration...")
            await self.test_dashboard_integration()
            
            # Test 4: Test real-time data processing
            logger.info("\n4. Testing Real-time Data Processing...")
            await self.test_realtime_processing()
            
            logger.info("\n✅ ALL INTEGRATION TESTS PASSED")
            
        except Exception as e:
            logger.error(f"❌ Integration test failed: {e}")
            import traceback
            traceback.print_exc()
    
    async def initialize_components(self):
        """Initialize all components"""
        try:
            # Initialize Traffic Interception System
            self.traffic_system = TrafficInterceptionSystem()
            logger.info("✅ Traffic Interception System initialized")
            
            # Initialize ML Pattern Engine
            self.ml_engine = PatternAnalysisEngine()
            logger.info("✅ ML Pattern Engine initialized")
            
            # Initialize Primary Jackpot Intelligence Engine
            self.intelligence_engine = PrimaryJackpotIntelligenceEngine()
            logger.info("✅ Primary Jackpot Intelligence Engine initialized")
            
            # Initialize Dashboard Server
            self.dashboard_server = DynamicDashboardServer()
            logger.info("✅ Dynamic Dashboard Server initialized")
            
        except Exception as e:
            logger.error(f"❌ Component initialization failed: {e}")
            raise
    
    async def test_data_flow(self):
        """Test data flow between components"""
        try:
            # Test traffic interception data generation
            logger.info("📡 Testing traffic interception data...")
            self.traffic_system.simulate_traffic_interception()
            logger.info("✅ Traffic interception simulation completed")
            
            # Test ML pattern analysis
            logger.info("🤖 Testing ML pattern analysis...")
            ml_report = self.ml_engine.generate_intelligence_report()
            logger.info(f"✅ Generated ML intelligence report")
            
            # Test intelligence processing
            logger.info("🧠 Testing intelligence processing...")
            intelligence_data = self.intelligence_engine.process_jackpot_intelligence()
            logger.info(f"✅ Processed intelligence for {len(intelligence_data)} matches")
            
            # Test data integration
            logger.info("🔄 Testing data integration...")
            summary = self.intelligence_engine.create_intelligence_summary(intelligence_data)
            logger.info(f"✅ Created intelligence summary")
            
            # Save test data
            self.intelligence_engine.save_intelligence_data(intelligence_data, summary)
            logger.info("✅ Intelligence data saved")
            
        except Exception as e:
            logger.error(f"❌ Data flow test failed: {e}")
            raise
    
    async def test_dashboard_integration(self):
        """Test dashboard integration"""
        try:
            # Test dashboard data loading
            logger.info("📊 Testing dashboard data loading...")
            intelligence_data = self.dashboard_server.loadIntelligenceData()
            logger.info(f"✅ Loaded {len(intelligence_data)} intelligence items")
            
            intelligence_summary = self.dashboard_server.loadIntelligenceSummary()
            logger.info("✅ Loaded intelligence summary")
            
            # Test dashboard data update
            logger.info("🔄 Testing dashboard data update...")
            self.dashboard_server.updateDashboardData()
            logger.info("✅ Dashboard data updated")
            
            # Test data saving
            logger.info("💾 Testing dashboard data saving...")
            self.dashboard_server.save_dashboard_data()
            logger.info("✅ Dashboard data saved")
            
        except Exception as e:
            logger.error(f"❌ Dashboard integration test failed: {e}")
            raise
    
    async def test_realtime_processing(self):
        """Test real-time data processing"""
        try:
            # Test WebSocket server startup
            logger.info("🔌 Testing WebSocket server startup...")
            
            # Start dashboard WebSocket server
            dashboard_task = asyncio.create_task(self.dashboard_server.start_websocket_server())
            await asyncio.sleep(2)  # Wait for server to start
            
            logger.info("✅ Dashboard WebSocket server started")
            
            # Test intelligence WebSocket server
            intelligence_task = asyncio.create_task(self.intelligence_engine.start_websocket_server())
            await asyncio.sleep(2)  # Wait for server to start
            
            logger.info("✅ Intelligence WebSocket server started")
            
            # Test data broadcasting
            logger.info("📡 Testing data broadcasting...")
            await self.intelligence_engine.broadcast_intelligence_data()
            logger.info("✅ Intelligence data broadcasted")
            
            await self.dashboard_server.broadcast_dashboard_data()
            logger.info("✅ Dashboard data broadcasted")
            
            # Cleanup
            dashboard_task.cancel()
            intelligence_task.cancel()
            
        except Exception as e:
            logger.error(f"❌ Real-time processing test failed: {e}")
            raise
    
    def check_file_integration(self):
        """Check if files are properly integrated"""
        logger.info("\n📁 Checking File Integration...")
        
        # Check required directories
        required_dirs = [
            'jackpot_intelligence',
            'intelligence_summaries', 
            'dashboard_data',
            'traffic-data',
            'ml_data',
            'predictions'
        ]
        
        for dir_name in required_dirs:
            if os.path.exists(dir_name):
                logger.info(f"✅ Directory exists: {dir_name}")
            else:
                logger.warning(f"⚠️ Directory missing: {dir_name}")
                os.makedirs(dir_name, exist_ok=True)
                logger.info(f"📁 Created directory: {dir_name}")
        
        # Check for data files
        data_files = [
            'jackpot_intelligence/current_intelligence.json',
            'dashboard_data/intelligence_data.json'
        ]
        
        for file_path in data_files:
            if os.path.exists(file_path):
                logger.info(f"✅ Data file exists: {file_path}")
            else:
                logger.warning(f"⚠️ Data file missing: {file_path}")

async def main():
    """Main test function"""
    test = ComponentIntegrationTest()
    
    # Check file integration first
    test.check_file_integration()
    
    # Run integration tests
    await test.test_component_integration()
    
    logger.info("\n🎉 COMPONENT INTEGRATION TEST COMPLETED")
    logger.info("=" * 50)

if __name__ == "__main__":
    asyncio.run(main())
