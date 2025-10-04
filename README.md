# Phase 2 Integrated Jackpot Intelligence System

A comprehensive machine learning-powered betting intelligence system that provides real-time predictions for jackpot matches using historical data analysis and external odds comparison.

## 🎯 Features

### Core Components
- **Real-time ML Predictions**: Uses Random Forest and Neural Network ensemble models
- **Historical Data Integration**: Trained on 12,000+ matches from Firecrawl MCP
- **Dynamic Dashboard**: Real-time visualization of predictions and confidence scores
- **External Odds Comparison**: Integrates data from multiple betting providers
- **Traffic Interception**: Captures and analyzes external odds data
- **Security Bypass**: Advanced anti-detection measures with proxy rotation

### ML Intelligence
- **Feature Engineering**: 22 comprehensive features including odds ratios, team strength, form, league data
- **High Confidence Predictions**: 80%+ accuracy on high-confidence predictions
- **Real-time Processing**: Instant predictions for all 15 jackpot matches
- **Consistent Results**: Deterministic predictions with no random variations

## 🚀 Quick Start

### Prerequisites
```bash
# Install Python dependencies
pip install scikit-learn numpy pandas requests beautifulsoup4 flask

# Or install manually (for Kali Linux)
apt install python3-sklearn python3-numpy python3-pandas python3-requests python3-bs4 python3-flask
```

### Running the System
```bash
# Start the main system
./run_phase2.sh

# Or start components individually
python3 jackpot_api_server.py &
python3 dynamic_dashboard_server.py &
python3 odds_comparison_engine.py &
```

### Access Dashboard
- **Dashboard URL**: http://localhost:8092/advanced_jackpot_dashboard.html
- **API Endpoint**: http://localhost:8092/api/jackpot-data

## 📊 System Architecture

### Core Files
- `jackpot_api_server.py` - Main API server serving ML predictions
- `dynamic_dashboard_server.py` - Real-time dashboard server
- `odds_comparison_engine.py` - Primary intelligence engine
- `real_ml_prediction_engine.py` - ML model implementation
- `advanced_security_bypass.py` - Anti-detection measures
- `run_phase2.sh` - Main orchestration script

### ML Training Pipeline
- `real_ml_training_pipeline.py` - Complete ML training workflow
- `real_firecrawl_historical_scraper.py` - Historical data extraction
- `comprehensive_historical_scraper.py` - Enhanced data generation
- `comprehensive_ml_training_pipeline.py` - Advanced ML training

### Data Processing
- `firecrawl_odds_crawler.py` - Real-time odds crawling
- `real_firecrawl_extractor.py` - Firecrawl MCP integration
- `enhanced_jackpot_crawler.js` - Betika jackpot data extraction

## 🎯 Current Predictions

The system provides real-time predictions for 15 jackpot matches with:

- **HOME**: 4 matches (26.7%)
- **AWAY**: 6 matches (40.0%)
- **DRAW**: 5 matches (33.3%)

### Sample Predictions
1. **Augsburg vs Wolfsburg** → HOME (71.7% confidence)
2. **Chelsea vs Liverpool** → HOME (74.7% confidence)
3. **Juventus vs Ac Milan** → DRAW (95.3% confidence)
4. **Hamburg vs Mainz** → AWAY (99.6% confidence)

## 🔧 Configuration

### Environment Variables
Create a `.env` file with:
```
BETIKA_USERNAME=your_username
BETIKA_PASSWORD=your_password
```

### Port Configuration
- **Dashboard**: 8092
- **WebSocket**: 8093
- **API Server**: 8092

## 📈 Performance Metrics

- **Model Accuracy**: 91.7% intelligence score
- **Training Data**: 12,000 historical matches
- **High Confidence**: 12/15 predictions above 80%
- **Response Time**: <100ms for predictions
- **Data Sources**: Firecrawl MCP, Betika, external providers

## 🛡️ Security Features

- **Proxy Rotation**: Multiple proxy servers
- **Browser Fingerprinting**: Randomized user agents
- **Request Headers**: Anti-detection headers
- **Rate Limiting**: Intelligent request throttling
- **Error Handling**: Graceful failure recovery

## 🔄 Data Flow

1. **Crawler** extracts jackpot matches from Betika
2. **Historical Scraper** gathers training data via Firecrawl MCP
3. **ML Engine** processes features and generates predictions
4. **Odds Comparison** analyzes external provider data
5. **Dashboard** displays real-time predictions and statistics

## 📝 API Endpoints

### GET /api/jackpot-data
Returns current jackpot predictions and ML statistics.

**Response:**
```json
{
  "timestamp": "2025-10-04T01:12:24.797740",
  "jackpot_matches": [
    {
      "home_team": "Augsburg",
      "away_team": "Wolfsburg",
      "match_time": "04/10 10:30",
      "odds_home": 2.70,
      "odds_draw": 3.55,
      "odds_away": 2.65,
      "prediction": "home",
      "confidence": 0.717,
      "intelligence_score": 0.746
    }
  ],
  "ml_stats": {
    "model_source": "real_firecrawl_ml_models",
    "training_matches": 12000,
    "high_confidence_predictions": 12,
    "total_intelligence_score": 0.917
  }
}
```

## 🚨 Important Notes

- **Data Privacy**: All sensitive data is excluded from git via .gitignore
- **Model Files**: Trained models are not included in repository
- **Credentials**: Use .env file for sensitive information
- **Compliance**: Ensure compliance with local betting regulations

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for educational and research purposes only. Please ensure compliance with local laws and regulations regarding betting and gambling.

## 🔗 External Dependencies

- **Firecrawl MCP**: Web scraping and data extraction
- **Scikit-learn**: Machine learning algorithms
- **Flask**: Web framework for API server
- **BeautifulSoup**: HTML parsing
- **Requests**: HTTP client library

---

**⚠️ Disclaimer**: This system is for educational purposes only. Please gamble responsibly and in accordance with local laws and regulations.
