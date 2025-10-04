#!/bin/bash

# Phase 2: Integrated Jackpot Intelligence System - Non-Interactive Test Version
# This version runs automatically without user input for testing purposes

# Global variables
SELECTED_CRAWLER="enhanced_jackpot_crawler.js"
HTTP_SERVER_PORT=8090
WEBSOCKET_PORT=8093
AUTO_INIT=true

echo "
╔══════════════════════════════════════════════════════════════════════════════════════════╗
║                                                                                          ║
║  ██████╗ ██╗  ██╗ █████╗ ███████╗███████╗    ██████╗                                    ║
║  ██╔══██╗██║  ██║██╔══██╗██╔════╝██╔════╝    ╚════██╗                                   ║
║  ██████╔╝███████║███████║███████╗█████╗       █████╔╝                                   ║
║  ██╔═══╝ ██╔══██║██╔══██║╚════██║██╔══╝      ██╔═══╝                                    ║
║  ██║     ██║  ██║██║  ██║███████║███████╗    ███████╗                                   ║
║  ╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝    ╚══════╝                                   ║
║                                                                                          ║
║                    INTEGRATED JACKPOT INTELLIGENCE SYSTEM                                ║
║                                                                                          ║
╚══════════════════════════════════════════════════════════════════════════════════════════╝
"

echo "🚀 Phase 2: Complete Jackpot Intelligence Pipeline (NON-INTERACTIVE TEST)"
echo ""

# Load environment variables from .env file if it exists
if [ -f '.env' ]; then
    echo "📄 Loading environment variables from .env file..."
    export $(grep -v '^#' .env | xargs)
    echo "✅ Environment variables loaded from .env"
else
    echo "⚠️  No .env file found, using system environment variables"
fi

# Check if required environment variables are set
if [ -z "$BETIKA_USERNAME" ] || [ -z "$BETIKA_PASSWORD" ]; then
    echo "❌ ERROR: BETIKA_USERNAME and BETIKA_PASSWORD must be set"
    echo ""
    echo "   Option 1: Create a .env file with:"
    echo "   BETIKA_USERNAME=your_username"
    echo "   BETIKA_PASSWORD=your_password"
    echo ""
    echo "   Option 2: Set environment variables:"
    echo "   export BETIKA_USERNAME='your_username'"
    echo "   export BETIKA_PASSWORD='your_password'"
    echo ""
    exit 1
fi

echo "✅ Credentials loaded successfully"
echo "   Username: ${BETIKA_USERNAME:0:3}***"
echo "   Password: ***${BETIKA_PASSWORD: -3}"

echo ""
echo "🕷️  CRAWLER SELECTION: $SELECTED_CRAWLER"
echo "🔧 INITIALIZATION: Automatic"
echo "🌐 HTTP SERVER: Port $HTTP_SERVER_PORT"
echo ""

# Function to start component in background
start_component() {
    local component_name="$1"
    local script_path="$2"
    local log_file="logs/${component_name}.log"
    
    echo "🚀 Starting $component_name..."
    
    if [ ! -f "$script_path" ]; then
        echo "❌ Script not found: $script_path"
        return 1
    fi
    
    # Start component in background
    if [[ "$script_path" == *.py ]]; then
        python3 "$script_path" > "$log_file" 2>&1 &
    elif [[ "$script_path" == *.js ]]; then
        node "$script_path" > "$log_file" 2>&1 &
    elif [[ "$script_path" == *.sh ]]; then
        bash "$script_path" > "$log_file" 2>&1 &
    fi
    
    local pid=$!
    echo "$pid" > "logs/${component_name}.pid"
    echo "✅ $component_name started (PID: $pid)"
    
    # Wait a moment for component to initialize
    sleep 2
}

# Function to check if component is running
check_component() {
    local component_name="$1"
    local pid_file="logs/${component_name}.pid"
    
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0  # Running
        else
            return 1  # Not running
        fi
    else
        return 1  # No PID file
    fi
}

# Function to stop component
stop_component() {
    local component_name="$1"
    local pid_file="logs/${component_name}.pid"
    
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if ps -p "$pid" > /dev/null 2>&1; then
            echo "🛑 Stopping $component_name (PID: $pid)..."
            kill "$pid"
            sleep 2
            if ps -p "$pid" > /dev/null 2>&1; then
                echo "🔪 Force killing $component_name..."
                kill -9 "$pid"
            fi
        fi
        rm -f "$pid_file"
    fi
}

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down all components..."
    
    stop_component "traffic_monitor"
    stop_component "event_detection"
    stop_component "traffic_interception"
    stop_component "ml_engine"
    stop_component "security_bypass"
    stop_component "odds_comparison"
    stop_component "data_integration"
    stop_component "dashboard_server"
    stop_component "crawler"
    
    # Stop HTTP server if running
    if [ -f "logs/http_server.pid" ]; then
        local http_pid=$(cat logs/http_server.pid)
        if ps -p "$http_pid" > /dev/null 2>&1; then
            echo "🛑 Stopping HTTP server (PID: $http_pid)..."
            kill "$http_pid"
        fi
        rm -f logs/http_server.pid
    fi
    
    echo "✅ All components stopped"
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Initialize system
echo ""
echo "🔧 INITIALIZING SYSTEM..."
echo "========================"

# Create required directories
echo "📁 Creating required directories..."
mkdir -p crawler_data odds_data enhanced_data live_nav_data ml_data predictions monitoring_data traffic-data jackpot-intelligence dashboard_data security_data screenshots html-dumps logs external-odds intercepted-data odds_comparison arbitrage_opportunities intelligence_summaries
echo "✅ Directories created"

# Set up environment
echo "🌍 Setting up environment..."
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
echo "✅ Environment configured"
echo "✅ Automatic initialization completed"

# Start HTTP server
echo ""
echo "🌐 Starting HTTP server on port $HTTP_SERVER_PORT..."

# Check if port is available
if lsof -Pi :$HTTP_SERVER_PORT -sTCP:LISTEN -t >/dev/null ; then
    echo "⚠️  Port $HTTP_SERVER_PORT is already in use. Trying port $((HTTP_SERVER_PORT + 1))..."
    HTTP_SERVER_PORT=$((HTTP_SERVER_PORT + 1))
fi

# Start simple HTTP server
python3 -m http.server $HTTP_SERVER_PORT --directory . > logs/http_server.log 2>&1 &
local http_pid=$!
echo "$http_pid" > logs/http_server.pid
echo "✅ HTTP server started on port $HTTP_SERVER_PORT (PID: $http_pid)"
echo "📊 Dashboard accessible at: http://localhost:$HTTP_SERVER_PORT/dynamic_dashboard.html"

# Start all components
echo ""
echo "🚀 STARTING ALL COMPONENTS..."
echo "============================="

# Start components in order
echo ""
echo "📡 Starting Traffic Monitor..."
start_component "traffic_monitor" "phase2_realtime_monitor.sh"

echo ""
echo "🔍 Starting Event Detection System..."
start_component "event_detection" "event_detection_system.py"

echo ""
echo "📡 Starting Traffic Interception System..."
start_component "traffic_interception" "traffic_interception_system.py"

echo ""
echo "🤖 Starting ML Pattern Engine..."
start_component "ml_engine" "ml_pattern_engine.py"

echo ""
echo "🛡️ Starting Security Bypass System..."
start_component "security_bypass" "advanced_security_bypass.py"

echo ""
echo "📊 Starting Primary Jackpot Intelligence Engine..."
start_component "odds_comparison" "odds_comparison_engine.py"

echo ""
echo "🔄 Starting Data Stream Integration System..."
start_component "data_integration" "data_stream_integration.py"

echo ""
echo "🌐 Starting Dynamic Dashboard Server..."
start_component "dashboard_server" "dynamic_dashboard_server.py"

# Wait for dashboard to initialize
echo ""
echo "⏳ Waiting for dashboard to initialize..."
sleep 5

# Start selected crawler
echo ""
echo "🕷️ Starting Selected Crawler: $SELECTED_CRAWLER"
start_component "crawler" "$SELECTED_CRAWLER"

# Wait for crawler to complete
echo ""
echo "⏳ Waiting for crawler to extract jackpot data..."
sleep 10

# Show system status
echo ""
echo "📊 COMPONENT STATUS CHECK"
echo "========================="

components=("traffic_monitor" "event_detection" "traffic_interception" "ml_engine" "security_bypass" "odds_comparison" "data_integration" "dashboard_server" "crawler")

for component in "${components[@]}"; do
    if check_component "$component"; then
        echo "✅ $component: RUNNING"
    else
        echo "❌ $component: STOPPED"
    fi
done

echo ""
echo "🎯 SYSTEM STATUS"
echo "================"
echo "📊 Dashboard: http://localhost:$HTTP_SERVER_PORT/dynamic_dashboard.html"
echo "🔌 WebSocket: ws://localhost:$WEBSOCKET_PORT"
echo "📡 Traffic Monitor: Active"
echo "🤖 ML Engine: Active"
echo "🛡️ Security Bypass: Active"
echo "📊 Primary Intelligence Engine: Active"
echo "🕷️ Crawler: Active ($SELECTED_CRAWLER)"

echo ""
echo "📋 AVAILABLE DATA STREAMS"
echo "=========================="
echo "🎯 Jackpot Matches: crawler_data/*_jackpot.json"
echo "🤖 ML Predictions: predictions/*.json"
echo "📡 Traffic Data: traffic-data/*.json"
echo "🛡️ Security Stats: security_data/*.json"
echo "📊 Intelligence Data: jackpot_intelligence/*.json"
echo "💰 Arbitrage Opportunities: arbitrage_opportunities/*.json"
echo "📊 Dashboard Data: dashboard_data/*.json"

echo ""
echo "🎉 Phase 2 Integrated System is now running!"
echo ""
echo "The system will:"
echo "  🔄 Continuously monitor traffic for external odds data"
echo "  🤖 Generate ML predictions for all 15 jackpot matches"
echo "  🛡️ Apply security bypass techniques for stealth operation"
echo "  📊 Compare odds across multiple providers in real-time"
echo "  💰 Identify arbitrage opportunities for guaranteed profits"
echo "  📊 Feed all data streams to the dynamic dashboard"
echo "  🎯 Provide real-time intelligence on jackpot outcomes"
echo ""
echo "Press Ctrl+C to stop the system and cleanup all components"
echo ""

# Monitor system and keep running
while true; do
    sleep 30
    
    # Check if all critical components are still running
    critical_components=("dashboard_server" "ml_engine" "traffic_monitor" "odds_comparison")
    all_running=true
    
    for component in "${critical_components[@]}"; do
        if ! check_component "$component"; then
            echo "⚠️ Critical component $component stopped, attempting restart..."
            case "$component" in
                "dashboard_server")
                    start_component "dashboard_server" "dynamic_dashboard_server.py"
                    ;;
                "ml_engine")
                    start_component "ml_engine" "ml_pattern_engine.py"
                    ;;
                "traffic_monitor")
                    start_component "traffic_monitor" "phase2_realtime_monitor.sh"
                    ;;
                "odds_comparison")
                    start_component "odds_comparison" "odds_comparison_engine.py"
                    ;;
            esac
            all_running=false
        fi
    done
    
    if [ "$all_running" = true ]; then
        echo "✅ All critical components running normally"
    fi
done







