// Zeko AI Knowledge Base Interface JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Get DOM elements
    const inputData = document.getElementById('input-data');
    const processBtn = document.getElementById('process-btn');
    const clearBtn = document.getElementById('clear-btn');
    const loadSampleBtn = document.getElementById('load-sample-btn');
    const dataTypeSelect = document.getElementById('data-type');
    
    const decisionResult = document.getElementById('decision-result');
    const insightsResult = document.getElementById('insights-result');
    
    // Knowledge graph elements
    const dataPointsCount = document.getElementById('data-points-count');
    const entitiesCount = document.getElementById('entities-count');
    const relationshipsCount = document.getElementById('relationships-count');
    const entitiesPreview = document.getElementById('entities-preview');
    const relationshipsPreview = document.getElementById('relationships-preview');
    
    // Feedback elements
    const feedbackText = document.getElementById('feedback-text');
    const feedbackRating = document.getElementById('feedback-rating');
    const feedbackBtn = document.getElementById('feedback-btn');

    // Sample data for testing
    const sampleData = {
        "company": {
            "name": "Zeko AI",
            "industry": "Artificial Intelligence",
            "founded": 2023,
            "employees": 50
        },
        "departments": [
            {
                "name": "Engineering",
                "head": "Dr. Sarah Chen",
                "roles": [
                    {
                        "title": "Senior Software Engineer",
                        "requirements": ["Python", "Machine Learning", "5+ years experience"],
                        "salary_range": "$120k-$180k"
                    },
                    {
                        "title": "Data Scientist",
                        "requirements": ["Statistics", "Python", "PhD preferred"],
                        "salary_range": "$130k-$200k"
                    }
                ]
            },
            {
                "name": "Product",
                "head": "Mike Johnson",
                "roles": [
                    {
                        "title": "Product Manager",
                        "requirements": ["Agile", "User Research", "3+ years experience"],
                        "salary_range": "$100k-$150k"
                    }
                ]
            }
        ],
        "hiring_pipeline": {
            "stages": ["Screening", "Technical Interview", "Final Round"],
            "success_rate": 0.75,
            "avg_time_to_hire": 45
        }
    };

    // Event listeners
    processBtn.addEventListener('click', processData);
    clearBtn.addEventListener('click', clearInput);
    loadSampleBtn.addEventListener('click', loadSampleData);
    feedbackBtn.addEventListener('click', submitFeedback);

    // Process data function
    async function processData() {
        try {
            // Show loading state
            setLoadingState(true);
            
            // Get input data
            const data = inputData.value.trim();
            if (!data) {
                showError('Please enter some data to process.');
                return;
            }

            // Parse data based on type
            let parsedData;
            const dataType = dataTypeSelect.value;
            
            if (dataType === 'json') {
                try {
                    parsedData = JSON.parse(data);
                } catch (e) {
                    showError('Invalid JSON format. Please check your input.');
                    return;
                }
            } else {
                parsedData = data;
            }

            // Send to API
            const response = await fetch('/api/process', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ data: parsedData })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();
            
            // Display results
            displayResults(result);
            
            // Show success state
            showSuccess('Data processed successfully!');
            
        } catch (error) {
            console.error('Error processing data:', error);
            showError('Error processing data: ' + error.message);
        } finally {
            setLoadingState(false);
        }
    }

    // Display results function
    function displayResults(result) {
        // Display decision
        if (result.decision) {
            decisionResult.textContent = JSON.stringify(result.decision, null, 2);
        }

        // Display insights
        if (result.insights && result.insights.length > 0) {
            const insightsText = result.insights.map(insight => 
                `Pattern: ${insight.pattern}\nConfidence: ${insight.confidence}\nEvidence: ${insight.evidence.join(', ')}\nTimestamp: ${insight.timestamp}\n`
            ).join('\n');
            insightsResult.textContent = insightsText;
        }

        // Display knowledge graph information
        if (result.knowledge_graph) {
            const kg = result.knowledge_graph;
            
            // Update statistics
            dataPointsCount.textContent = kg.total_data_points || 0;
            entitiesCount.textContent = kg.entities_ingested || 0;
            relationshipsCount.textContent = kg.relationships_created || 0;

            // Display sample entities
            if (kg.sample_entities && kg.sample_entities.length > 0) {
                const entitiesText = kg.sample_entities.map(entity => 
                    `Type: ${entity.type}\nName: ${entity.name}\nValue: ${entity.value}\nData Type: ${entity.data_type}\n`
                ).join('\n');
                entitiesPreview.innerHTML = `<pre>${entitiesText}</pre>`;
            } else {
                entitiesPreview.innerHTML = '<pre>No entities to display</pre>';
            }

            // Display sample relationships
            if (kg.sample_relationships && kg.sample_relationships.length > 0) {
                const relationshipsText = kg.sample_relationships.map(rel => 
                    `Source: ${rel.source}\nTarget: ${rel.target}\nType: ${rel.type}\n`
                ).join('\n');
                relationshipsPreview.innerHTML = `<pre>${relationshipsText}</pre>`;
            } else {
                relationshipsPreview.innerHTML = '<pre>No relationships to display</pre>';
            }
        }
    }

    // Clear input function
    function clearInput() {
        inputData.value = '';
        decisionResult.textContent = '';
        insightsResult.textContent = '';
        entitiesPreview.innerHTML = '';
        relationshipsPreview.innerHTML = '';
        dataPointsCount.textContent = '-';
        entitiesCount.textContent = '-';
        relationshipsCount.textContent = '-';
        
        // Clear feedback
        feedbackText.value = '';
        feedbackRating.value = '';
    }

    // Load sample data function
    function loadSampleData() {
        inputData.value = JSON.stringify(sampleData, null, 2);
        dataTypeSelect.value = 'json';
    }

    // Submit feedback function
    async function submitFeedback() {
        try {
            const feedback = feedbackText.value.trim();
            const rating = parseFloat(feedbackRating.value);

            if (!feedback) {
                showError('Please enter feedback text.');
                return;
            }

            if (isNaN(rating) || rating < 0 || rating > 1) {
                showError('Please enter a valid rating between 0.0 and 1.0.');
                return;
            }

            // Get the last decision (this is a simplified approach)
            const decisionText = decisionResult.textContent;
            if (!decisionText) {
                showError('No decision to provide feedback on. Please process some data first.');
                return;
            }

            let decision;
            try {
                decision = JSON.parse(decisionText);
            } catch (e) {
                showError('Invalid decision format.');
                return;
            }

            const response = await fetch('/api/feedback', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    decision: decision,
                    feedback: feedback,
                    rating: rating
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();
            
            if (result.status === 'success') {
                showSuccess('Feedback submitted successfully!');
                feedbackText.value = '';
                feedbackRating.value = '';
            } else {
                showError('Failed to submit feedback.');
            }

        } catch (error) {
            console.error('Error submitting feedback:', error);
            showError('Error submitting feedback: ' + error.message);
        }
    }

    // Utility functions
    function setLoadingState(loading) {
        if (loading) {
            processBtn.disabled = true;
            processBtn.textContent = 'Processing...';
            processBtn.classList.add('loading');
        } else {
            processBtn.disabled = false;
            processBtn.textContent = 'Process & Ingest Data';
            processBtn.classList.remove('loading');
        }
    }

    function showSuccess(message) {
        // Create a temporary success message
        const successDiv = document.createElement('div');
        successDiv.textContent = message;
        successDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #28a745;
            color: white;
            padding: 15px 20px;
            border-radius: 5px;
            z-index: 1000;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        `;
        document.body.appendChild(successDiv);
        
        setTimeout(() => {
            document.body.removeChild(successDiv);
        }, 3000);
    }

    function showError(message) {
        // Create a temporary error message
        const errorDiv = document.createElement('div');
        errorDiv.textContent = message;
        errorDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #dc3545;
            color: white;
            padding: 15px 20px;
            border-radius: 5px;
            z-index: 1000;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        `;
        document.body.appendChild(errorDiv);
        
        setTimeout(() => {
            document.body.removeChild(errorDiv);
        }, 5000);
    }

    // Initialize the interface
    console.log('Zeko AI Knowledge Base Interface loaded successfully!');
});