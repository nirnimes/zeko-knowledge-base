# Cursor IDE Quick Reference for Self-Learning Intelligence Loop

## 🚀 Essential Cursor Commands

### Project Setup
```bash
# Open project in Cursor
File → Open Folder → zeko-ai-mvp

# Open terminal
Ctrl + `

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Cursor-Specific Shortcuts
```bash
Ctrl + L          # Open chat panel
Ctrl + I          # Agent mode (generate code)
Ctrl + K          # Edit with natural language
Ctrl + `          # Open integrated terminal
Ctrl + Shift + P  # Command palette
```

## 📁 Project Structure Context

### Use @ Symbols for Context
```bash
@folder src/                    # Include entire source directory
@file requirements.txt          # Reference dependencies
@cursorrules                   # Include project rules
@file run_mvp.py              # Reference demo script
@file test_simple.py           # Reference test suite
```

### Key Files to Reference
```
zeko-ai-mvp/
├── .cursorrules               # Project rules for AI
├── src/intelligence_loop/     # Core AI components
├── requirements.txt           # Dependencies
├── run_mvp.py               # Demo runner
├── test_simple.py            # Test suite
└── README.md                 # Project documentation
```

## 🧠 AI Development with Cursor

### Generate New Components
```bash
# In Cursor chat (Ctrl+L):
"Create a new learning algorithm for pattern discovery"
"Implement a confidence calibration system"
"Add a performance monitoring dashboard"
"Generate tests for the learning engine"
```

### Multi-File Editing
```bash
# Modify interconnected components:
"Update the learning engine to work with the new decision maker"
"Add comprehensive logging to all components"
"Implement error handling across the entire system"
"Add type hints to all functions"
```

### Code Generation Examples
```python
# Generate data processor methods
"Add a method to process image data in the data processor"

# Generate learning algorithms
"Implement a clustering algorithm for pattern discovery"

# Generate decision logic
"Add a confidence scoring system to the decision maker"

# Generate feedback systems
"Create a feedback analysis module for the feedback collector"
```

## 🔧 Common Cursor Prompts

### Project Setup
```bash
"Set up a Python virtual environment for this project"
"Install all required dependencies from requirements.txt"
"Create a development environment configuration"
```

### Code Generation
```bash
"Generate a comprehensive test suite for the intelligence loop"
"Create documentation for all public methods"
"Implement error handling for all components"
"Add type hints to all functions and classes"
```

### Debugging
```bash
"Help me debug this error in the learning engine"
"Explain why this pattern discovery isn't working"
"Show me how to improve the decision confidence scoring"
```

### Performance Optimization
```bash
"Optimize the data processing for large datasets"
"Implement caching for the learning engine"
"Add memory management to prevent memory leaks"
"Create performance benchmarks for the system"
```

## 📊 Testing and Validation

### Run Tests
```bash
# Test individual components
python test_simple.py

# Run the full demo
python run_mvp.py

# Interactive testing
python -c "from src.intelligence_loop import create_intelligence_loop; loop = create_intelligence_loop()"
```

### Generate Tests with Cursor
```bash
"Create unit tests for the data processor"
"Generate integration tests for the learning loop"
"Add performance tests for the decision maker"
"Create test data for the feedback collector"
```

## 🎯 Development Workflow

### 1. Start with Project Rules
```markdown
# In .cursorrules:
- Local-first architecture (no external dependencies)
- Transparent, auditable learning processes
- Human-in-the-loop decision making
- Comprehensive logging and observability
- Modular, testable components
```

### 2. Use Context-Aware Development
```bash
# Include relevant context
@folder src/intelligence_loop/
@file requirements.txt
@cursorrules
```

### 3. Iterative Development
```bash
# Phase 1: Basic functionality
"Implement basic data processing"

# Phase 2: Add learning
"Add pattern discovery to the learning engine"

# Phase 3: Add feedback
"Implement feedback collection and improvement"
```

## 🔍 Debugging with Cursor

### Common Issues and Solutions

#### Import Errors
```bash
# Check Python path
"Help me fix the import error for intelligence_loop"

# Verify virtual environment
"Make sure I'm using the correct Python environment"
```

#### Performance Issues
```bash
# Optimize data processing
"Help me optimize the data processor for large inputs"

# Memory management
"Implement memory-efficient processing for the learning engine"
```

#### Learning Problems
```bash
# Debug pattern discovery
"Why isn't the learning engine discovering patterns?"

# Improve decision making
"How can I improve the confidence scoring in the decision maker?"
```

## 📈 Monitoring and Observability

### Logging with Cursor
```python
# Generate comprehensive logging
"Add detailed logging to all components"
"Create a logging configuration for the entire system"
"Implement log rotation and management"
```

### Performance Monitoring
```python
# Add performance tracking
"Create performance metrics for the learning loop"
"Implement monitoring for decision accuracy"
"Add memory usage tracking"
```

## 🚀 Advanced Features

### Local AI Model Integration
```python
# Generate local AI components
"Implement local embedding models using sentence-transformers"
"Add pattern recognition with scikit-learn"
"Create lightweight LLM integration with transformers"
```

### Web Interface Development
```python
# Build web components
"Create a FastAPI web service for the intelligence loop"
"Build a real-time monitoring dashboard"
"Implement interactive feedback collection"
```

## 📚 Quick Commands Reference

### File Operations
```bash
Ctrl + N          # New file
Ctrl + S          # Save file
Ctrl + Shift + S  # Save all files
Ctrl + W          # Close file
```

### Code Navigation
```bash
Ctrl + P          # Quick file open
Ctrl + Shift + O  # Go to symbol
Ctrl + T          # Go to type
Ctrl + G          # Go to line
```

### AI Assistance
```bash
Ctrl + L          # Chat with AI
Ctrl + I          # Generate code
Ctrl + K          # Edit with AI
Tab               # Accept AI suggestions
```

### Terminal Operations
```bash
Ctrl + `          # Toggle terminal
Ctrl + Shift + `  # New terminal
Ctrl + C          # Stop running process
```

## 🎯 Best Practices

### 1. Use @ Symbols Strategically
```bash
# Include relevant context
@folder src/                    # For component development
@file requirements.txt          # For dependency management
@cursorrules                   # For project guidelines
```

### 2. Leverage Agent Mode
```bash
# Generate complex implementations
"Implement a complete learning algorithm"
"Create a comprehensive test suite"
"Build a performance monitoring system"
```

### 3. Iterative Development
```bash
# Start simple, add complexity
"Implement basic functionality first"
"Add learning capabilities incrementally"
"Integrate feedback systems gradually"
```

### 4. Comprehensive Testing
```bash
# Test everything thoroughly
"Generate tests for all components"
"Create integration tests for the full loop"
"Add performance benchmarks"
```

## 🎉 Success Checklist

### Project Setup
- [ ] Virtual environment created and activated
- [ ] Dependencies installed from requirements.txt
- [ ] Project structure organized properly
- [ ] Cursor rules configured

### Development
- [ ] Core components implemented
- [ ] Learning algorithms working
- [ ] Decision making functional
- [ ] Feedback collection operational

### Testing
- [ ] Unit tests passing
- [ ] Integration tests working
- [ ] Performance acceptable
- [ ] Error handling robust

### Documentation
- [ ] Code documented
- [ ] README updated
- [ ] Usage examples provided
- [ ] Troubleshooting guide created

---

**Ready to build your self-learning intelligence loop?** Use this quick reference to leverage Cursor's capabilities effectively! 