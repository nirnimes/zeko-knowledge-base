# Zeko Knowledge Base - AI Self-Learning Intelligence System

## 🚀 Overview

Zeko Knowledge Base is a comprehensive AI self-learning intelligence system that implements advanced pattern recognition, knowledge graph construction, and decision-making capabilities. The system is designed to process pipeline data, extract insights, and continuously learn from feedback.

## 📁 Project Structure

```
zeko-knowledge-base/
├── 01-strategic-foundation/          # Strategic planning and foundation
├── 02-architecture-blueprint/         # System architecture and blueprints
├── zeko-ai-mvp/                      # Core MVP implementation
│   ├── src/intelligence_loop/        # Core intelligence components
│   ├── frontend/                     # Web-based testing interface
│   ├── test_data/                    # Test datasets
│   └── requirements.txt              # Python dependencies
└── zeko-pipeline-intelligence/       # Advanced pipeline intelligence system
    ├── src/                          # Source code modules
    │   ├── data_ingestion/          # Data processing and validation
    │   ├── knowledge_graph/          # Graphiti integration
    │   ├── pattern_recognition/      # 7 types of pattern analysis
    │   ├── insights/                 # AI insights generation
    │   ├── monitoring/               # System monitoring
    │   └── utils/                    # Utility functions
    ├── tests/                        # Test suites
    └── data/                         # Data storage
```

## 🎯 Key Features

### 1. **Intelligence Loop MVP** (`zeko-ai-mvp/`)
- **Self-learning intelligence loop** with feedback mechanisms
- **Web-based frontend** for real-time testing and visualization
- **Knowledge graph integration** with Graphiti
- **Pattern recognition** across multiple data types
- **Decision-making engine** with confidence scoring

### 2. **Advanced Pipeline Intelligence** (`zeko-pipeline-intelligence/`)
- **7 Pattern Recognition Modules**:
  - Structural Relationship Analysis
  - Causal Inference Detection
  - Temporal Dynamics Analysis
  - Anomaly Detection
  - Hierarchical Decomposition
  - Association Rules Mining
  - Graph-Based Analysis

- **Real-time Data Processing**:
  - Incremental data ingestion
  - Entity and relationship extraction
  - Deduplication and validation
  - Performance tracking

- **AI-Powered Insights**:
  - Google Gemini integration
  - Statistical validation
  - Confidence scoring
  - Continuous learning

## 🛠️ Technology Stack

### Backend
- **Python 3.8+**
- **FastAPI** - Web framework
- **Uvicorn** - ASGI server
- **Graphiti** - Knowledge graph
- **Google Generative AI** - LLM integration
- **Pandas/NumPy** - Data processing
- **Scikit-learn** - Machine learning
- **NetworkX** - Graph analysis

### Frontend
- **HTML5/CSS3** - Modern responsive design
- **JavaScript** - Interactive components
- **Chart.js** - Data visualization
- **Real-time updates** - WebSocket integration

## 🚀 Quick Start

### Prerequisites
```bash
# Python 3.8+ required
python --version

# Install dependencies
pip install -r zeko-ai-mvp/requirements.txt
pip install -r zeko-pipeline-intelligence/requirements.txt
```

### Running the MVP Frontend
```bash
cd zeko-ai-mvp
python run_mvp.py
# Visit: http://127.0.0.1:8000
```

### Running the Advanced System
```bash
cd zeko-pipeline-intelligence
python main.py --test
```

## 📊 Data Processing Capabilities

### Supported Data Formats
- **JSON pipeline data** with nested structures
- **Applicant information** (skills, experience, demographics)
- **Interview data** (scheduling, feedback, outcomes)
- **Temporal data** (timestamps, durations, cycles)
- **Categorical data** (locations, roles, departments)

### Pattern Recognition Types
1. **Structural Analysis**: Location hierarchies, skill categorizations
2. **Causal Inference**: Interview performance → hiring decisions
3. **Temporal Dynamics**: Seasonal patterns, response times
4. **Anomaly Detection**: Statistical outliers, behavioral anomalies
5. **Hierarchical Decomposition**: Skill trees, organizational structures
6. **Association Rules**: Co-occurrence patterns, correlations
7. **Graph Analysis**: Network structures, community detection

## 🔧 Configuration

### Environment Variables
```bash
# Google AI Configuration
GOOGLE_API_KEY=your_google_api_key

# Database Configuration
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# Processing Configuration
BATCH_SIZE=100
MAX_WORKERS=4
```

## 📈 Monitoring & Analytics

### Real-time Metrics
- **Data ingestion rates**
- **Entity extraction accuracy**
- **Pattern recognition confidence**
- **System performance metrics**
- **Learning feedback loops**

### Visualization Features
- **Knowledge graph statistics**
- **Pattern recognition results**
- **AI decision insights**
- **Performance dashboards**
- **Interactive data exploration**

## 🧪 Testing

### MVP Testing
```bash
cd zeko-ai-mvp
python test_simple.py
python test_comprehensive_mvp.py
```

### Advanced System Testing
```bash
cd zeko-pipeline-intelligence
python -m pytest tests/
```

## 🔒 Security

- **API key management** with environment variables
- **Input validation** and sanitization
- **Error handling** with detailed logging
- **Rate limiting** for API endpoints
- **Secure data processing** pipelines

## 📚 Documentation

- **Development Guide**: `zeko-ai-mvp/CURSOR_DEVELOPMENT_GUIDE.md`
- **Quick Reference**: `zeko-ai-mvp/CURSOR_QUICK_REFERENCE.md`
- **Architecture Blueprint**: `02-architecture-blueprint/README.md`
- **Strategic Foundation**: `01-strategic-foundation/README.md`

## 🤝 Contributing

1. **Fork the repository**
2. **Create a feature branch**
3. **Make your changes**
4. **Add tests**
5. **Submit a pull request**

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the documentation in each module
2. Review the test files for usage examples
3. Check the logs for detailed error information

## 🎯 Roadmap

- [ ] **Enhanced Pattern Recognition**: More sophisticated algorithms
- [ ] **Real-time Collaboration**: Multi-user support
- [ ] **Advanced Visualizations**: 3D graph representations
- [ ] **Mobile Interface**: Responsive mobile app
- [ ] **API Documentation**: OpenAPI/Swagger integration
- [ ] **Performance Optimization**: Caching and optimization
- [ ] **Machine Learning Models**: Custom ML model integration

---

**Built with ❤️ for AI-powered knowledge management and decision intelligence.** 