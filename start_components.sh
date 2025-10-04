#!/bin/bash

# Quick Component Startup Script
echo "🚀 Starting Phase 2 Components..."

# Create required directories
mkdir -p jackpot_intelligence intelligence_summaries dashboard_data traffic-data ml_data predictions intercepted-data external-odds

# Start components in background
echo "1. Starting Event Detection System..."
python3 event_detection_system.py &
sleep 2

echo "2. Starting Traffic Interception System..."
python3 traffic_interception_system.py &
sleep 2

echo "3. Starting ML Pattern Engine..."
python3 ml_pattern_engine.py &
sleep 2

echo "4. Starting Primary Jackpot Intelligence Engine..."
python3 odds_comparison_engine.py &
sleep 3

echo "5. Starting Data Stream Integration..."
python3 data_stream_integration.py &
sleep 2

echo "6. Starting Advanced Security Bypass..."
python3 advanced_security_bypass.py &
sleep 2

echo "7. Starting Dynamic Dashboard Server..."
python3 dynamic_dashboard_server.py &
sleep 3

echo "8. Starting Enhanced Jackpot Crawler..."
node enhanced_jackpot_crawler.js &
sleep 2

echo "✅ All components started!"
echo "📊 Dashboard accessible at: http://localhost:8090/dynamic_dashboard.html"
echo "🔌 WebSocket servers running on ports 8093-8097"

# Wait for user input to stop
echo "Press Ctrl+C to stop all components"
wait






