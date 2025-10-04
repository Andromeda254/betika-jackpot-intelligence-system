#!/usr/bin/env python3

"""
Traffic Interception System
Intercepts and decrypts traffic from external odds providers for jackpot intelligence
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
import re
import base64
from urllib.parse import urlparse, parse_qs

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class InterceptedData:
    """Intercepted data structure"""
    timestamp: str
    source: str
    url: str
    method: str
    headers: Dict
    payload: Optional[str]
    response_data: Optional[str]
    odds_data: Dict
    match_references: List[str]

@dataclass
class OddsProviderData:
    """External odds provider data"""
    provider: str
    match_id: str
    home_odds: float
    draw_odds: float
    away_odds: float
    timestamp: str
    confidence: float

class TrafficInterceptionSystem:
    def __init__(self):
        self.is_running = False
        self.websocket_port = 8094
        self.clients = set()
        
        # Data storage
        self.intercepted_data = []
        self.odds_provider_data = []
        self.external_odds_cache = {}
        
        # Target patterns for interception
        self.target_patterns = [
            r'odds.*api',
            r'betting.*api',
            r'sports.*odds',
            r'jackpot.*data',
            r'match.*prediction',
            r'external.*odds',
            r'provider.*api'
        ]
        
        # Known odds providers
        self.known_providers = [
            'bet365', 'betfair', 'pinnacle', 'sportingbet', 'williamhill',
            'ladbrokes', 'coral', 'skybet', 'betfred', 'unibet'
        ]
        
        # Initialize directories
        os.makedirs('traffic-data', exist_ok=True)
        os.makedirs('intercepted-data', exist_ok=True)
        os.makedirs('external-odds', exist_ok=True)
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"🛑 Received signal {signum}, shutting down traffic interception...")
        self.is_running = False
        sys.exit(0)
    
    def start_traffic_capture(self):
        """Start traffic capture using tcpdump or similar"""
        logger.info("📡 Starting traffic capture...")
        
        try:
            # Start tcpdump to capture HTTP/HTTPS traffic
            # This is a simplified version - in reality you'd need more sophisticated capture
            self.tcpdump_process = subprocess.Popen(
                ['tcpdump', '-i', 'any', '-s', '0', '-w', 'traffic-data/capture.pcap'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            logger.info(f"✅ Traffic capture started (PID: {self.tcpdump_process.pid})")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to start traffic capture: {e}")
            return False
    
    def simulate_traffic_interception(self):
        """Simulate traffic interception for demonstration"""
        logger.info("🔄 Simulating traffic interception...")
        
        # Simulate intercepted API calls
        simulated_calls = [
            {
                'url': 'https://api.bet365.com/v1/odds/sports',
                'method': 'GET',
                'headers': {'User-Agent': 'Mozilla/5.0', 'Authorization': 'Bearer token123'},
                'payload': None,
                'response': {
                    'matches': [
                        {'id': 'match_1', 'home_odds': 1.85, 'draw_odds': 3.20, 'away_odds': 2.10},
                        {'id': 'match_2', 'home_odds': 2.15, 'draw_odds': 3.00, 'away_odds': 1.95},
                        {'id': 'match_3', 'home_odds': 1.75, 'draw_odds': 3.40, 'away_odds': 2.25}
                    ]
                }
            },
            {
                'url': 'https://api.betfair.com/exchange/betting/rest/v1/listMarketBook',
                'method': 'POST',
                'headers': {'Content-Type': 'application/json'},
                'payload': '{"marketIds": ["1.123456789"], "priceProjection": {"priceData": ["EX_BEST_OFFERS"]}}',
                'response': {
                    'result': [
                        {
                            'marketId': '1.123456789',
                            'runners': [
                                {'selectionId': 1, 'ex': {'availableToBack': [{'price': 1.80}]}},
                                {'selectionId': 2, 'ex': {'availableToBack': [{'price': 3.30}]}},
                                {'selectionId': 3, 'ex': {'availableToBack': [{'price': 2.05}]}}
                            ]
                        }
                    ]
                }
            },
            {
                'url': 'https://api.pinnacle.com/v1/fixtures',
                'method': 'GET',
                'headers': {'Accept': 'application/json'},
                'payload': None,
                'response': {
                    'fixtures': [
                        {'id': 'fixture_1', 'home': 1.90, 'draw': 3.10, 'away': 2.00},
                        {'id': 'fixture_2', 'home': 2.05, 'draw': 2.95, 'away': 1.90},
                        {'id': 'fixture_3', 'home': 1.80, 'draw': 3.25, 'away': 2.15}
                    ]
                }
            }
        ]
        
        for call in simulated_calls:
            intercepted_data = InterceptedData(
                timestamp=datetime.now().isoformat(),
                source=self.extract_provider_from_url(call['url']),
                url=call['url'],
                method=call['method'],
                headers=call['headers'],
                payload=call['payload'],
                response_data=json.dumps(call['response']),
                odds_data=self.extract_odds_from_response(call['response']),
                match_references=self.extract_match_references(call['response'])
            )
            
            self.intercepted_data.append(intercepted_data)
            self.process_intercepted_data(intercepted_data)
    
    def extract_provider_from_url(self, url: str) -> str:
        """Extract provider name from URL"""
        parsed_url = urlparse(url)
        domain = parsed_url.netloc.lower()
        
        for provider in self.known_providers:
            if provider in domain:
                return provider
        
        return 'unknown'
    
    def extract_odds_from_response(self, response_data: Dict) -> Dict:
        """Extract odds data from API response"""
        odds_data = {}
        
        # Handle different API response formats
        if 'matches' in response_data:
            for match in response_data['matches']:
                match_id = match.get('id', 'unknown')
                odds_data[match_id] = {
                    'home': match.get('home_odds', 0),
                    'draw': match.get('draw_odds', 0),
                    'away': match.get('away_odds', 0)
                }
        
        elif 'result' in response_data:
            for result in response_data['result']:
                if 'runners' in result:
                    for i, runner in enumerate(result['runners']):
                        match_id = f"match_{i+1}"
                        price = runner.get('ex', {}).get('availableToBack', [{}])[0].get('price', 0)
                        if i == 0:
                            odds_data[match_id] = {'home': price, 'draw': 0, 'away': 0}
                        elif i == 1:
                            if match_id in odds_data:
                                odds_data[match_id]['draw'] = price
                        elif i == 2:
                            if match_id in odds_data:
                                odds_data[match_id]['away'] = price
        
        elif 'fixtures' in response_data:
            for fixture in response_data['fixtures']:
                match_id = fixture.get('id', 'unknown')
                odds_data[match_id] = {
                    'home': fixture.get('home', 0),
                    'draw': fixture.get('draw', 0),
                    'away': fixture.get('away', 0)
                }
        
        return odds_data
    
    def extract_match_references(self, response_data: Dict) -> List[str]:
        """Extract match references from response data"""
        references = []
        
        # Look for match IDs, fixture IDs, etc.
        if 'matches' in response_data:
            references.extend([match.get('id') for match in response_data['matches'] if match.get('id')])
        
        if 'result' in response_data:
            for result in response_data['result']:
                if 'marketId' in result:
                    references.append(result['marketId'])
        
        if 'fixtures' in response_data:
            references.extend([fixture.get('id') for fixture in response_data['fixtures'] if fixture.get('id')])
        
        return [ref for ref in references if ref]
    
    def process_intercepted_data(self, data: InterceptedData):
        """Process intercepted data and extract useful information"""
        logger.info(f"🔍 Processing intercepted data from {data.source}")
        
        # Extract odds data for each match
        for match_id, odds in data.odds_data.items():
            if odds['home'] > 0 and odds['draw'] > 0 and odds['away'] > 0:
                odds_provider_data = OddsProviderData(
                    provider=data.source,
                    match_id=match_id,
                    home_odds=odds['home'],
                    draw_odds=odds['draw'],
                    away_odds=odds['away'],
                    timestamp=data.timestamp,
                    confidence=0.8
                )
                
                self.odds_provider_data.append(odds_provider_data)
                
                # Cache external odds
                if match_id not in self.external_odds_cache:
                    self.external_odds_cache[match_id] = []
                self.external_odds_cache[match_id].append(odds_provider_data)
        
        # Save intercepted data
        self.save_intercepted_data(data)
        
        # Update external odds files
        self.update_external_odds_files()
    
    def save_intercepted_data(self, data: InterceptedData):
        """Save intercepted data to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"intercepted-data/intercepted_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(asdict(data), f, indent=2)
        
        logger.info(f"💾 Intercepted data saved to {filename}")
    
    def update_external_odds_files(self):
        """Update external odds files for other components"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"external-odds/external_odds_{timestamp}.json"
        
        data = {
            'timestamp': datetime.now().isoformat(),
            'odds_provider_data': [asdict(odds) for odds in self.odds_provider_data],
            'external_odds_cache': {
                match_id: [asdict(odds) for odds in odds_list]
                for match_id, odds_list in self.external_odds_cache.items()
            },
            'total_providers': len(set(odds.provider for odds in self.odds_provider_data)),
            'total_matches': len(self.external_odds_cache)
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"💾 External odds data saved to {filename}")
        
        # Also save a current snapshot for dashboard
        current_filename = "external-odds/current_external_odds.json"
        with open(current_filename, 'w') as f:
            json.dump(data, f, indent=2)
    
    async def start_websocket_server(self):
        """Start WebSocket server for real-time updates"""
        async def handle_client(websocket, path):
            self.clients.add(websocket)
            logger.info(f"🔌 Traffic interception client connected: {websocket.remote_address}")
            
            try:
                # Send initial data
                await websocket.send(json.dumps({
                    'type': 'intercepted_data',
                    'data': {
                        'total_intercepted': len(self.intercepted_data),
                        'total_odds': len(self.odds_provider_data),
                        'providers': list(set(odds.provider for odds in self.odds_provider_data)),
                        'matches': list(self.external_odds_cache.keys())
                    }
                }))
                
                async for message in websocket:
                    data = json.loads(message)
                    if data.get('type') == 'ping':
                        await websocket.send(json.dumps({'type': 'pong'}))
                    elif data.get('type') == 'get_odds':
                        await websocket.send(json.dumps({
                            'type': 'odds_data',
                            'data': [asdict(odds) for odds in self.odds_provider_data[-50:]]  # Last 50 odds
                        }))
                        
            except websockets.exceptions.ConnectionClosed:
                pass
            finally:
                self.clients.remove(websocket)
                logger.info(f"🔌 Traffic interception client disconnected: {websocket.remote_address}")
        
        logger.info(f"🚀 Starting Traffic Interception WebSocket server on port {self.websocket_port}")
        await websockets.serve(handle_client, "localhost", self.websocket_port)
    
    async def broadcast_intercepted_data(self):
        """Broadcast intercepted data to connected clients"""
        if not self.clients:
            return
        
        message = {
            'type': 'intercepted_data',
            'data': {
                'total_intercepted': len(self.intercepted_data),
                'total_odds': len(self.odds_provider_data),
                'providers': list(set(odds.provider for odds in self.odds_provider_data)),
                'matches': list(self.external_odds_cache.keys()),
                'latest_data': [asdict(data) for data in self.intercepted_data[-5:]] if self.intercepted_data else []
            }
        }
        
        disconnected_clients = set()
        for client in self.clients:
            try:
                await client.send(json.dumps(message))
            except websockets.exceptions.ConnectionClosed:
                disconnected_clients.add(client)
        
        # Remove disconnected clients
        self.clients -= disconnected_clients
    
    def get_external_odds_for_match(self, match_id: str) -> List[OddsProviderData]:
        """Get external odds data for a specific match"""
        return self.external_odds_cache.get(match_id, [])
    
    def get_latest_odds_summary(self) -> Dict:
        """Get latest odds summary for dashboard"""
        return {
            'timestamp': datetime.now().isoformat(),
            'total_providers': len(set(odds.provider for odds in self.odds_provider_data)),
            'total_matches': len(self.external_odds_cache),
            'total_odds': len(self.odds_provider_data),
            'providers': list(set(odds.provider for odds in self.odds_provider_data)),
            'matches_with_odds': list(self.external_odds_cache.keys())
        }
    
    async def run(self):
        """Main run loop"""
        logger.info("🚀 Traffic Interception System started")
        
        # Start WebSocket server
        websocket_task = asyncio.create_task(self.start_websocket_server())
        
        # Start traffic capture
        self.start_traffic_capture()
        
        self.is_running = True
        
        try:
            while self.is_running:
                # Simulate traffic interception (in real implementation, this would be actual interception)
                self.simulate_traffic_interception()
                
                # Broadcast to clients
                await self.broadcast_intercepted_data()
                
                # Wait before next interception cycle
                await asyncio.sleep(10)  # Intercept every 10 seconds
                
        except KeyboardInterrupt:
            logger.info("🛑 Traffic Interception System stopped by user")
        finally:
            self.is_running = False
            websocket_task.cancel()
            
            # Stop traffic capture
            if hasattr(self, 'tcpdump_process'):
                self.tcpdump_process.terminate()
            
            logger.info("✅ Traffic Interception System shutdown complete")

if __name__ == "__main__":
    interception_system = TrafficInterceptionSystem()
    asyncio.run(interception_system.run())
