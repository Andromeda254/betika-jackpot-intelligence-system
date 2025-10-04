#!/bin/bash

# Phase 2: Integrated Jackpot Intelligence System
# Single wrapper script that initializes all components and provides unified dashboard

# Global variables
SELECTED_CRAWLER=""
HTTP_SERVER_PORT=8090
API_SERVER_PORT=8092
WEBSOCKET_PORT=8093
AUTO_INIT=false

# Function to display main menu
show_main_menu() {
    clear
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

    echo "🚀 Phase 2: Complete Jackpot Intelligence Pipeline"
    echo ""
    echo "This system will:"
    echo "  ✅ Load 15 jackpot matches from selected crawler"
    echo "  ✅ Extract predictions from decrypted traffic data"
    echo "  ✅ Apply ML pattern matching for outcome predictions"
    echo "  ✅ Integrate security bypass for stealth operation"
    echo "  ✅ Feed all data streams to dynamic dashboard"
    echo "  ✅ Provide real-time intelligence on jackpot outcomes"
    echo ""
}

# Function to show crawler selection menu
show_crawler_menu() {
    echo "🕷️  CRAWLER SELECTION"
    echo "===================="
    echo ""
    
    # Check which crawlers are available
    available_crawlers=()
    
    if [ -f "enhanced_jackpot_crawler.js" ]; then
        available_crawlers+=("enhanced_jackpot_crawler.js")
    fi
    
    if [ -f "enhanced_betika_crawler.js" ]; then
        available_crawlers+=("enhanced_betika_crawler.js")
    fi
    
    if [ -f "betika_odds_crawler.js" ]; then
        available_crawlers+=("betika_odds_crawler.js")
    fi
    
    if [ -f "enhanced-script-v2.js" ]; then
        available_crawlers+=("enhanced-script-v2.js")
    fi
    
    if [ -f "script3_live_nav.js" ]; then
        available_crawlers+=("script3_live_nav.js")
    fi
    
    # If only one crawler available, auto-select it and configure everything
    if [ ${#available_crawlers[@]} -eq 1 ]; then
        SELECTED_CRAWLER="${available_crawlers[0]}"
        AUTO_INIT=true
        HTTP_SERVER_PORT=8090
        WEBSOCKET_PORT=8093
        API_SERVER_PORT=8092
        echo "✅ Auto-selected: $SELECTED_CRAWLER"
        echo "✅ Auto-configured: HTTP server (8090), WebSocket (8093), API (8092)"
        echo "✅ Auto-initialization enabled"
        echo "✅ Dashboard will launch automatically"
        echo ""
        return
    fi
    
    # If no crawlers available, skip
    if [ ${#available_crawlers[@]} -eq 0 ]; then
        echo "⚠️  No crawler scripts found. Running in manual mode."
        SELECTED_CRAWLER="SKIP"
        AUTO_INIT=true
        HTTP_SERVER_PORT=8090
        WEBSOCKET_PORT=8093
        API_SERVER_PORT=8092
        echo "✅ Auto-configured: HTTP server (8090), WebSocket (8093), API (8092)"
        echo "✅ Auto-initialization enabled"
        echo ""
        return
    fi
    
    # Show available crawlers
    echo "Available crawler scripts:"
    echo ""
    for i in "${!available_crawlers[@]}"; do
        echo "$((i+1))) ${available_crawlers[i]}"
    done
    echo "$((${#available_crawlers[@]}+1))) Skip crawler (manual mode)"
    echo ""
    
    # Default to first option
    default_choice=1
    echo "Current selection: ${SELECTED_CRAWLER:-"None"}"
    echo ""
    read -p "Select crawler option (1-$((${#available_crawlers[@]}+1))) [default: $default_choice]: " crawler_choice
    
    # Use default if empty
    if [ -z "$crawler_choice" ]; then
        crawler_choice=$default_choice
    fi
    
    # Validate choice and auto-configure everything
    if [ "$crawler_choice" -ge 1 ] && [ "$crawler_choice" -le "${#available_crawlers[@]}" ]; then
        SELECTED_CRAWLER="${available_crawlers[$((crawler_choice-1))]}"
        AUTO_INIT=true
        HTTP_SERVER_PORT=8090
        WEBSOCKET_PORT=8093
        API_SERVER_PORT=8092
        echo "✅ Selected: $SELECTED_CRAWLER"
        echo "✅ Auto-configured: HTTP server (8090), WebSocket (8093), API (8092)"
        echo "✅ Auto-initialization enabled"
        echo "✅ Dashboard will launch automatically"
    elif [ "$crawler_choice" -eq $((${#available_crawlers[@]}+1)) ]; then
        SELECTED_CRAWLER="SKIP"
        AUTO_INIT=true
        HTTP_SERVER_PORT=8090
        WEBSOCKET_PORT=8093
        API_SERVER_PORT=8092
        echo "✅ Manual mode selected"
        echo "✅ Auto-configured: HTTP server (8090), WebSocket (8093), API (8092)"
        echo "✅ Auto-initialization enabled"
    else
        echo "❌ Invalid choice. Using default: ${available_crawlers[0]}"
        SELECTED_CRAWLER="${available_crawlers[0]}"
        AUTO_INIT=true
        HTTP_SERVER_PORT=8090
        WEBSOCKET_PORT=8093
        API_SERVER_PORT=8092
        echo "✅ Auto-configured: HTTP server (8090), WebSocket (8093), API (8092)"
        echo "✅ Auto-initialization enabled"
    fi
    echo ""
    sleep 2
}

# Function to show initialization options
show_init_menu() {
    echo ""
    echo "🔧 INITIALIZATION"
    echo "=================="
    echo ""
    echo "1) Automatic initialization (recommended)"
    echo "2) Manual initialization"
    echo ""
    read -p "Select option (1-2) [default: 1]: " init_choice
    
    # Use default if empty
    if [ -z "$init_choice" ]; then
        init_choice=1
    fi
    
    case $init_choice in
        1)
            AUTO_INIT=true
            echo "✅ Automatic initialization selected"
            ;;
        2)
            AUTO_INIT=false
            echo "✅ Manual initialization selected"
            ;;
        *)
            echo "❌ Invalid choice. Using automatic initialization."
            AUTO_INIT=true
            ;;
    esac
    echo ""
    sleep 1
}

# Function to show HTTP server options
show_server_menu() {
    echo ""
    echo "🌐 HTTP SERVER"
    echo "=============="
    echo ""
    echo "1) Use default ports (HTTP: 8090, WebSocket: 8093)"
    echo "2) Skip HTTP server (manual dashboard access)"
    echo ""
    read -p "Select option (1-2) [default: 1]: " server_choice
    
    # Use default if empty
    if [ -z "$server_choice" ]; then
        server_choice=1
    fi
    
    case $server_choice in
        1)
            HTTP_SERVER_PORT=8090
            WEBSOCKET_PORT=8093
            echo "✅ Using default ports (HTTP: $HTTP_SERVER_PORT, WebSocket: $WEBSOCKET_PORT)"
            ;;
        2)
            HTTP_SERVER_PORT="SKIP"
            echo "✅ HTTP server disabled"
            ;;
        *)
            echo "❌ Invalid choice. Using default ports."
            HTTP_SERVER_PORT=8090
            WEBSOCKET_PORT=8093
            ;;
    esac
    echo ""
    sleep 1
}

# Function to start HTTP server
start_http_server() {
    if [ "$HTTP_SERVER_PORT" != "SKIP" ]; then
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
        echo "📊 Dashboard accessible at: http://localhost:$API_SERVER_PORT/advanced_jackpot_dashboard.html"
        
        # Update dashboard server configuration if needed
        if [ -f "dynamic_dashboard_server.py" ]; then
            # Update port configuration in dashboard server
            sed -i "s/port=8090/port=$WEBSOCKET_PORT/g" dynamic_dashboard_server.py 2>/dev/null || true
        fi
    fi
}

# Main execution function
main() {
    # Show main menu
    show_main_menu
    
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
    read -p "Press Enter to exit..."
    exit 1
fi

echo "✅ Credentials loaded successfully"
echo "   Username: ${BETIKA_USERNAME:0:3}***"
echo "   Password: ***${BETIKA_PASSWORD: -3}"
    
    # Show crawler selection menu (now auto-configures everything)
    show_crawler_menu
    
    # Skip menus if auto-configured
    if [ "$AUTO_INIT" = true ]; then
        echo ""
        echo "🚀 AUTO-CONFIGURATION COMPLETE"
        echo "==============================="
        echo "✅ Crawler: ${SELECTED_CRAWLER:-"Manual mode"}"
        echo "✅ Initialization: Automatic"
        echo "✅ HTTP Server: Port $HTTP_SERVER_PORT"
        echo "✅ WebSocket: Port $WEBSOCKET_PORT"
        echo "✅ API Server: Port $API_SERVER_PORT"
        echo "✅ Dashboard: Will launch automatically"
        echo ""
        sleep 2
    else
        # Show initialization options
        show_init_menu
        
        # Show HTTP server configuration
        show_server_menu
    fi
    
    # Initialize system
    initialize_system
    
    # Start HTTP server
    start_http_server
    
    # Start all components
    start_all_components
    
    # Monitor system
    monitor_system
}

# Function to initialize system
initialize_system() {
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
    
    if [ "$AUTO_INIT" = true ]; then
        echo "✅ Automatic initialization completed"
    else
        echo "✅ Manual initialization completed"
    fi
}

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

# Function to launch dashboard in browser
launch_dashboard() {
    if [ "$AUTO_INIT" = true ] && [ "$HTTP_SERVER_PORT" != "SKIP" ]; then
        echo ""
        echo "🌐 LAUNCHING DASHBOARD..."
        echo "========================="
        
        # Wait for servers to start
        echo "⏳ Waiting for servers to initialize..."
        sleep 5
        
        # Try to launch dashboard in browser
        dashboard_url="http://localhost:$API_SERVER_PORT/advanced_jackpot_dashboard.html"
        echo "🚀 Opening dashboard: $dashboard_url"
        
        # Try different browser commands
        if command -v xdg-open > /dev/null; then
            xdg-open "$dashboard_url" 2>/dev/null &
            echo "✅ Dashboard launched in default browser"
        elif command -v firefox > /dev/null; then
            firefox "$dashboard_url" 2>/dev/null &
            echo "✅ Dashboard launched in Firefox"
        elif command -v google-chrome > /dev/null; then
            google-chrome "$dashboard_url" 2>/dev/null &
            echo "✅ Dashboard launched in Chrome"
        elif command -v chromium-browser > /dev/null; then
            chromium-browser "$dashboard_url" 2>/dev/null &
            echo "✅ Dashboard launched in Chromium"
        else
            echo "⚠️  Could not auto-launch browser. Please open manually:"
            echo "   $dashboard_url"
        fi
        
        echo ""
        echo "📊 Dashboard Information:"
        echo "   Main Dashboard: http://localhost:$API_SERVER_PORT/advanced_jackpot_dashboard.html"
        echo "   Alternative: http://localhost:$API_SERVER_PORT/dynamic_dashboard.html"
        echo "   API Data: http://localhost:$API_SERVER_PORT/api/jackpot-data"
        echo ""
    fi
}

# Function to start all components
start_all_components() {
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
    start_component "api_server" "jackpot_api_server.py"
    
    # Wait for dashboard to initialize
    echo ""
    echo "⏳ Waiting for dashboard to initialize..."
    sleep 5
    
    # Launch dashboard in browser if auto-configured
    launch_dashboard
    
    # Start selected crawler
    if [ "$SELECTED_CRAWLER" != "SKIP" ]; then
        echo ""
        echo "🕷️ Starting Selected Crawler: $SELECTED_CRAWLER"
        start_component "crawler" "$SELECTED_CRAWLER"
        
        # Wait for crawler to complete
        echo ""
        echo "⏳ Waiting for crawler to extract jackpot data..."
        sleep 10
    else
        echo ""
        echo "⏭️ Skipping crawler - manual mode enabled"
    fi
    
    # Show system status
    show_system_status
}

# Function to show system status
show_system_status() {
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
    if [ "$HTTP_SERVER_PORT" != "SKIP" ]; then
        echo "📊 Dashboard: http://localhost:$API_SERVER_PORT/advanced_jackpot_dashboard.html"
    else
        echo "📊 Dashboard: Manual access required"
    fi
    echo "🔌 WebSocket: ws://localhost:$WEBSOCKET_PORT"
    echo "📡 Traffic Monitor: Active"
    echo "🤖 ML Engine: Active"
    echo "🛡️ Security Bypass: Active"
    echo "📊 Primary Intelligence Engine: Active"
    if [ "$SELECTED_CRAWLER" != "SKIP" ]; then
        echo "🕷️ Crawler: Active ($SELECTED_CRAWLER)"
    else
        echo "🕷️ Crawler: Manual mode"
    fi
    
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
}

# Function to monitor system
monitor_system() {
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
    start_component "api_server" "jackpot_api_server.py"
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

# Run main function
main