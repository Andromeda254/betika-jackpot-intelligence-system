#!/usr/bin/env python3

"""
Data Stream Integration System
Ensures all components feed their output data streams to the dashboard dynamically
"""

import asyncio
import json
import time
import logging
from datetime import datetime
from typing import Dict, List, Optional
import os
import glob
import threading
import websockets
from dataclasses import dataclass, asdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class DataStream:
    """Data stream configuration"""
    component: str
    data_type: str
    file_pattern: str
    last_update: str
    data_count: int
    status: str

class DataStreamIntegration:
    def __init__(self):
        self.is_running = False
        self.websocket_port = 8096
        self.clients = set()
        
        # Data stream configurations
        self.data_streams = {
            'crawler': DataStream(
                component='crawler',
                data_type='jackpot_matches',
                file_pattern='crawler_data/*_jackpot.json',
                last_update='',
                data_count=0,
                status='inactive'
            ),
            'ml_engine': DataStream(
                component='ml_engine',
                data_type='predictions',
                file_pattern='predictions/*.json',
                last_update='',
                data_count=0,
                status='inactive'
            ),
            'traffic_interception': DataStream(
                component='traffic_interception',
                data_type='external_odds',
                file_pattern='external-odds/*.json',
                last_update='',
                data_count=0,
                status='inactive'
            ),
            'security_bypass': DataStream(
                component='security_bypass',
                data_type='security_stats',
                file_pattern='security_data/*.json',
                last_update='',
                data_count=0,
                status='inactive'
            ),
            'event_detection': DataStream(
                component='event_detection',
                data_type='events',
                file_pattern='monitoring_data/*.json',
                last_update='',
                data_count=0,
                status='inactive'
            ),
            'traffic_monitor': DataStream(
                component='traffic_monitor',
                data_type='traffic_data',
                file_pattern='traffic-data/*.json',
                last_update='',
                data_count=0,
                status='inactive'
            )
        }
        
        # Initialize directories
        os.makedirs('data_integration', exist_ok=True)
        os.makedirs('dashboard_feeds', exist_ok=True)
        
        logger.info("🔄 Data Stream Integration System initialized")
    
    def monitor_data_streams(self):
        """Monitor all data streams for updates"""
        logger.info("📊 Monitoring data streams...")
        
        for stream_name, stream in self.data_streams.items():
            try:
                # Check for files matching the pattern
                files = glob.glob(stream.file_pattern)
                
                if files:
                    # Get the most recent file
                    latest_file = max(files, key=os.path.getctime)
                    file_time = os.path.getctime(latest_file)
                    
                    # Check if file was updated recently
                    if file_time > time.time() - 60:  # Updated within last minute
                        stream.status = 'active'
                        stream.last_update = datetime.fromtimestamp(file_time).isoformat()
                        stream.data_count = len(files)
                        
                        # Process the data for dashboard
                        self.process_stream_data(stream_name, latest_file)
                        
                        logger.info(f"✅ {stream_name}: {stream.data_count} files, last update: {stream.last_update}")
                    else:
                        stream.status = 'idle'
                        logger.info(f"⏸️ {stream_name}: No recent updates")
                else:
                    stream.status = 'inactive'
                    logger.info(f"❌ {stream_name}: No data files found")
                    
            except Exception as e:
                logger.error(f"❌ Error monitoring {stream_name}: {e}")
                stream.status = 'error'
    
    def process_stream_data(self, stream_name: str, file_path: str):
        """Process data from a stream for dashboard consumption"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Create dashboard-ready format
            dashboard_data = {
                'stream_name': stream_name,
                'timestamp': datetime.now().isoformat(),
                'source_file': file_path,
                'data': data,
                'processed_at': datetime.now().isoformat()
            }
            
            # Save processed data
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            processed_file = f"dashboard_feeds/{stream_name}_{timestamp}.json"
            
            with open(processed_file, 'w') as f:
                json.dump(dashboard_data, f, indent=2)
            
            # Also save current snapshot
            current_file = f"dashboard_feeds/current_{stream_name}.json"
            with open(current_file, 'w') as f:
                json.dump(dashboard_data, f, indent=2)
            
            logger.info(f"💾 Processed {stream_name} data for dashboard")
            
        except Exception as e:
            logger.error(f"❌ Error processing {stream_name} data: {e}")
    
    def create_unified_dashboard_data(self) -> Dict:
        """Create unified dashboard data from all streams"""
        unified_data = {
            'timestamp': datetime.now().isoformat(),
            'streams': {},
            'summary': {
                'total_streams': len(self.data_streams),
                'active_streams': 0,
                'total_data_files': 0
            }
        }
        
        # Collect data from all streams
        for stream_name, stream in self.data_streams.items():
            unified_data['streams'][stream_name] = asdict(stream)
            
            if stream.status == 'active':
                unified_data['summary']['active_streams'] += 1
            
            unified_data['summary']['total_data_files'] += stream.data_count
            
            # Try to load current data
            current_file = f"dashboard_feeds/current_{stream_name}.json"
            if os.path.exists(current_file):
                try:
                    with open(current_file, 'r') as f:
                        stream_data = json.load(f)
                        unified_data['streams'][stream_name]['current_data'] = stream_data
                except Exception as e:
                    logger.warning(f"⚠️ Could not load current data for {stream_name}: {e}")
        
        return unified_data
    
    def save_unified_data(self, unified_data: Dict):
        """Save unified dashboard data"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"data_integration/unified_dashboard_data_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(unified_data, f, indent=2)
        
        # Also save current unified data
        current_filename = "data_integration/current_unified_data.json"
        with open(current_filename, 'w') as f:
            json.dump(unified_data, f, indent=2)
        
        logger.info(f"💾 Unified dashboard data saved to {filename}")
    
    async def start_websocket_server(self):
        """Start WebSocket server for real-time updates"""
        async def handle_client(websocket, path):
            self.clients.add(websocket)
            logger.info(f"🔌 Data integration client connected: {websocket.remote_address}")
            
            try:
                # Send initial unified data
                unified_data = self.create_unified_dashboard_data()
                await websocket.send(json.dumps({
                    'type': 'unified_data',
                    'data': unified_data
                }))
                
                async for message in websocket:
                    data = json.loads(message)
                    if data.get('type') == 'ping':
                        await websocket.send(json.dumps({'type': 'pong'}))
                    elif data.get('type') == 'get_unified_data':
                        unified_data = self.create_unified_dashboard_data()
                        await websocket.send(json.dumps({
                            'type': 'unified_data',
                            'data': unified_data
                        }))
                        
            except websockets.exceptions.ConnectionClosed:
                pass
            finally:
                self.clients.remove(websocket)
                logger.info(f"🔌 Data integration client disconnected: {websocket.remote_address}")
        
        logger.info(f"🚀 Starting Data Integration WebSocket server on port {self.websocket_port}")
        await websockets.serve(handle_client, "localhost", self.websocket_port)
    
    async def broadcast_unified_data(self):
        """Broadcast unified data to connected clients"""
        if not self.clients:
            return
        
        unified_data = self.create_unified_dashboard_data()
        
        message = {
            'type': 'unified_data',
            'data': unified_data
        }
        
        disconnected_clients = set()
        for client in self.clients:
            try:
                await client.send(json.dumps(message))
            except websockets.exceptions.ConnectionClosed:
                disconnected_clients.add(client)
        
        # Remove disconnected clients
        self.clients -= disconnected_clients
    
    def get_integration_summary(self) -> Dict:
        """Get integration summary for monitoring"""
        return {
            'timestamp': datetime.now().isoformat(),
            'total_streams': len(self.data_streams),
            'active_streams': sum(1 for s in self.data_streams.values() if s.status == 'active'),
            'idle_streams': sum(1 for s in self.data_streams.values() if s.status == 'idle'),
            'inactive_streams': sum(1 for s in self.data_streams.values() if s.status == 'inactive'),
            'error_streams': sum(1 for s in self.data_streams.values() if s.status == 'error'),
            'total_data_files': sum(s.data_count for s in self.data_streams.values()),
            'streams': {name: asdict(stream) for name, stream in self.data_streams.items()}
        }
    
    async def run(self):
        """Main run loop"""
        logger.info("🚀 Data Stream Integration System started")
        
        # Start WebSocket server
        websocket_task = asyncio.create_task(self.start_websocket_server())
        
        self.is_running = True
        
        try:
            while self.is_running:
                # Monitor all data streams
                self.monitor_data_streams()
                
                # Create unified dashboard data
                unified_data = self.create_unified_dashboard_data()
                
                # Save unified data
                self.save_unified_data(unified_data)
                
                # Broadcast to clients
                await self.broadcast_unified_data()
                
                # Wait before next cycle
                await asyncio.sleep(10)  # Check every 10 seconds
                
        except KeyboardInterrupt:
            logger.info("🛑 Data Stream Integration System stopped by user")
        finally:
            self.is_running = False
            websocket_task.cancel()
            logger.info("✅ Data Stream Integration System shutdown complete")

if __name__ == "__main__":
    integration_system = DataStreamIntegration()
    asyncio.run(integration_system.run())







