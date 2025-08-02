# Zeko AI Pipeline Intelligence System

A comprehensive hiring pipeline intelligence system using Graphiti knowledge graphs to analyze hiring data and provide actionable insights.

## 🚀 Features

### Core Capabilities
- **Knowledge Graph Integration**: Uses Graphiti for episode-based knowledge storage
- **Incremental Data Processing**: Processes new data automatically without duplication
- **Pattern Recognition**: Implements 7 types of pattern recognition for hiring insights
- **Real-time Monitoring**: Continuous monitoring of new data files
- **Temporal Awareness**: Bi-temporal relationships for all hiring events
- **RAG System**: Retrieval-Augmented Generation for actionable insights

### Pattern Recognition Types
1. **Structural Relationships**: Hierarchical patterns and organizational structures
2. **Causal Inference**: Cause-effect relationships in hiring outcomes
3. **Temporal Dynamics**: Trends, seasonality, and cycles in hiring data
4. **Anomaly Detection**: Outliers in candidate behavior and interview performance
5. **Hierarchical Decomposition**: Nested categorization of candidates and requirements
6. **Association Rules**: Co-occurrence patterns in successful hires
7. **Graph-based Analysis**: Network relationships between entities

## 📋 Prerequisites

### Required Services
- **Neo4j Database**: For knowledge graph storage
- **OpenAI API**: For LLM and embedding services

### Python Dependencies
- Python 3.8+
- See `requirements.txt` for complete list

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd zeko-pipeline-intelligence
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   Create a `.env` file with your configuration:
   ```env
   # Database Configuration
   NEO4J_URL=bolt://localhost:7687
   NEO4J_USERNAME=neo4j
   NEO4J_PASSWORD=your_password

   # OpenAI Configuration
   OPENAI_API_KEY=your_openai_api_key
   LLM_MODEL=gpt-4o-mini
   SMALL_MODEL=gpt-4o-mini
   EMBEDDING_MODEL=text-embedding-3-small

   # Data Paths
   APPLICANT_DATA_PATH=./data/raw/applicants/
   INTERVIEW_DATA_PATH=./data/raw/interviews/

   # Processing Configuration
   MONITORING_INTERVAL=5
   MAX_RESULTS=10
   BATCH_SIZE=100
   ```

## 🏗️ Project Structure

```
zeko-pipeline-intelligence/
├── src/
│   ├── data_ingestion/          # Data processing and validation
│   ├── knowledge_graph/         # Graphiti brain and entity extraction
│   ├── pattern_recognition/     # Pattern analysis modules
│   ├── insights/               # RAG system and insight generation
│   ├── monitoring/             # Pipeline monitoring and alerting
│   └── utils/                 # Configuration and helper utilities
├── data/
│   ├── raw/                   # Raw data files
│   ├── processed/             # Processed data
│   └── knowledge_graph/       # Knowledge graph exports
├── tests/                     # Test files
├── config.py                  # Configuration management
├── main.py                    # Main application entry point
└── requirements.txt           # Python dependencies
```

## 🚀 Usage

### Quick Start

1. **Test the system**:
   ```bash
   python main.py --test
   ```

2. **Start monitoring mode**:
   ```bash
   python main.py --monitor
   ```

### Data Format

#### Applicant Data Format
```json
{
  "data": {
    "applicants": [
      {
        "candidateId": "unique_id",
        "name": "Candidate Name",
        "email": "candidate@email.com",
        "phone": "+1234567890",
        "status": "Attempted",
        "isShortlisted": true,
        "isScheduled": true,
        "interviewAttempted": true,
        "mustHaveMatched": 8,
        "mustHaveTotal": 10,
        "couldHaveMatched": 6,
        "couldHaveTotal": 8,
        "redFlagsMatched": 0,
        "redFlagsTotal": 2,
        "expectedCTC": "50000",
        "earliestStartDate": "2025-01-15",
        "currentLocation": "New York",
        "permanentLocation": "California",
        "createdAt": "2025-01-01T10:00:00Z",
        "interviewStartDateTime": "2025-01-05T14:00:00Z",
        "interviewEndDateTime": "2025-01-05T15:00:00Z"
      }
    ]
  }
}
```

#### Interview Data Format
```json
{
  "data": {
    "responses": [
      {
        "responseId": "unique_response_id",
        "candidateId": "unique_id",
        "candidateName": "Candidate Name",
        "score": 85,
        "status": "Completed",
        "questionAttempted": 10,
        "timeTaken": 45,
        "param1": 8,
        "param2": 7,
        "param3": 9,
        "param4": 8,
        "param5": 7,
        "param6": 8,
        "param8": 9,
        "param10": 8,
        "pronunciation": 8.5,
        "fluency": 8.0,
        "communicationScore": 8.2,
        "cvPercentile": 85,
        "cvSkills": "Python, Machine Learning, Data Analysis",
        "hrScreeningMatchPercentage": 90,
        "hrScreeningFit": "Good",
        "attemptType": "First",
        "attemptCount": 1,
        "screenLeaveCount": 0,
        "cheatingProbability": "Low",
        "interviewStartDateTime": "2025-01-05T14:00:00Z"
      }
    ]
  }
}
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEO4J_URL` | Neo4j database URL | `bolt://localhost:7687` |
| `NEO4J_USERNAME` | Neo4j username | `neo4j` |
| `NEO4J_PASSWORD` | Neo4j password | `password` |
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `LLM_MODEL` | LLM model name | `gpt-4o-mini` |
| `EMBEDDING_MODEL` | Embedding model | `text-embedding-3-small` |
| `MONITORING_INTERVAL` | Monitoring interval (minutes) | `5` |
| `MAX_RESULTS` | Max query results | `10` |

### Feature Flags

| Flag | Description | Default |
|------|-------------|---------|
| `ENABLE_REAL_TIME_PROCESSING` | Enable real-time processing | `true` |
| `ENABLE_PATTERN_DISCOVERY` | Enable pattern discovery | `true` |
| `ENABLE_ANOMALY_DETECTION` | Enable anomaly detection | `true` |
| `DEBUG_MODE` | Enable debug mode | `false` |

## 📊 Monitoring and Analytics

### System Status
The system provides comprehensive monitoring:
- **Processing Statistics**: Track processed applicants and interviews
- **Error Monitoring**: Monitor processing errors and success rates
- **Performance Metrics**: Track processing time and efficiency
- **Knowledge Graph Stats**: Monitor episode creation and pattern discovery

### Analytics Queries
The system automatically queries for insights:
- Common patterns in successful interviews
- Screening criteria correlations
- Pipeline bottlenecks
- Communication skill predictors
- Geographical patterns

## 🧪 Testing

### Run System Tests
```bash
python main.py --test
```

### Test Individual Components
```bash
# Test knowledge graph
python -m pytest tests/test_knowledge_graph.py

# Test pattern recognition
python -m pytest tests/test_pattern_recognition.py

# Test data processing
python -m pytest tests/test_data_processing.py
```

## 🔍 Troubleshooting

### Common Issues

1. **Configuration Errors**
   - Ensure all required environment variables are set
   - Verify Neo4j database is accessible
   - Check OpenAI API key is valid

2. **Data Processing Errors**
   - Validate JSON file format
   - Check required fields in data
   - Verify timestamp formats

3. **Knowledge Graph Issues**
   - Ensure Graphiti is properly initialized
   - Check database connectivity
   - Verify episode creation permissions

### Logging
Logs are written to:
- Console output
- `zeko_pipeline_intelligence.log` file

Log levels can be configured via `LOG_LEVEL` environment variable.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the configuration documentation

## 🔮 Roadmap

### Planned Features
- [ ] Web-based dashboard
- [ ] Advanced visualization tools
- [ ] API endpoints for external integration
- [ ] Machine learning model integration
- [ ] Advanced anomaly detection algorithms
- [ ] Real-time alerting system
- [ ] Multi-tenant support
- [ ] Advanced analytics dashboard

### Performance Optimizations
- [ ] Parallel processing for large datasets
- [ ] Caching layer for frequent queries
- [ ] Database optimization
- [ ] Memory usage optimization 