# Design Document

## Overview

The Censys Host Summarizer is a full-stack web application that provides AI-powered cybersecurity analysis of host data. The system consists of a Python Flask backend that processes Censys host data and integrates with Google's Gemini API for intelligent summarization, paired with a simple HTML/CSS/JavaScript frontend for user interaction.

## Architecture

The application follows a traditional client-server architecture with AI integration:

```
┌─────────────────┐    HTTP Requests    ┌─────────────────┐    API Calls    ┌─────────────────┐
│   Frontend      │ ──────────────────► │   Flask Backend │ ──────────────► │   Gemini API    │
│   (HTML/JS/CSS) │ ◄────────────────── │   (Python)      │ ◄────────────── │   (Google)      │
└─────────────────┘    JSON Responses   └─────────────────┘    AI Summaries └─────────────────┘
                                                │
                                                ▼
                                        ┌─────────────────┐
                                        │ hosts_dataset   │
                                        │     .json       │
                                        └─────────────────┘
```

### Key Components:
- **Frontend**: Single-page application with dropdown selection, data display, and summary viewing
- **Backend API**: Flask server with REST endpoints for data retrieval and AI summarization
- **AI Integration**: Google Gemini API for natural language summarization
- **Data Layer**: JSON file-based storage for host information

## Components and Interfaces

### Frontend Components

#### 1. Host Selector Component
- **Purpose**: Dropdown interface for IP address selection
- **Implementation**: HTML `<select>` element populated via JavaScript
- **Data Source**: GET request to `/api/hosts` endpoint

#### 2. Raw Data Display Component
- **Purpose**: Shows formatted JSON data for selected host
- **Implementation**: Styled `<pre>` or `<div>` with syntax highlighting
- **Trigger**: IP address selection change event

#### 3. Summary Display Component
- **Purpose**: Renders AI-generated cybersecurity summary
- **Implementation**: Formatted HTML container with loading states
- **Trigger**: "Generate Summary" button click

#### 4. Control Panel Component
- **Purpose**: Houses action buttons and status indicators
- **Implementation**: Button group with loading/error state management

### Backend Components

#### 1. Data Manager
```python
class DataManager:
    def load_dataset(self) -> dict
    def get_host_by_ip(self, ip_address: str) -> dict
    def get_all_ips(self) -> list
```

#### 2. AI Summarizer
```python
class AISummarizer:
    def __init__(self, api_key: str)
    def create_prompt(self, host_data: dict) -> str
    def generate_summary(self, prompt: str) -> str
```

#### 3. API Endpoints
- `GET /api/hosts` - Returns list of available IP addresses
- `GET /api/host/<ip>` - Returns raw host data for specific IP
- `POST /api/summarize/<ip>` - Returns AI-generated summary for host

### API Interface Specifications

#### GET /api/hosts
```json
{
  "ips": ["192.168.1.1", "10.0.0.1", "172.16.0.1"]
}
```

#### GET /api/host/<ip>
```json
{
  "ip": "192.168.1.1",
  "location": {...},
  "services": [...],
  "software": [...],
  "vulnerabilities": [...]
}
```

#### POST /api/summarize/<ip>
```json
{
  "ip": "192.168.1.1",
  "summary": "This host presents a moderate security risk...",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Data Models

### Host Data Structure
Based on typical Censys data format:
```json
{
  "ip": "string",
  "location": {
    "country": "string",
    "city": "string",
    "coordinates": [lat, lng]
  },
  "services": [
    {
      "port": "number",
      "protocol": "string",
      "service_name": "string",
      "banner": "string"
    }
  ],
  "software": [
    {
      "product": "string",
      "version": "string",
      "vendor": "string"
    }
  ],
  "vulnerabilities": [
    {
      "cve": "string",
      "severity": "string",
      "description": "string"
    }
  ]
}
```

### AI Prompt Template
```
You are a cybersecurity analyst reviewing host information. Analyze the following data and provide a concise professional summary highlighting critical security information:

IP Address: {ip}
Location: {location}
Services: {services}
Software: {software}
Vulnerabilities: {vulnerabilities}

Please provide:
1. Overall security assessment (Low/Medium/High risk)
2. Key security concerns
3. Recommended actions
4. Notable findings

Keep the summary under 200 words and focus on actionable insights.
```

## Error Handling

### Frontend Error Handling
- **Network Errors**: Display user-friendly messages for connection issues
- **API Errors**: Show specific error messages returned from backend
- **Validation Errors**: Prevent invalid operations (e.g., summarize without selection)
- **Loading States**: Provide visual feedback during API calls

### Backend Error Handling
- **Missing Data**: Return 404 for non-existent IP addresses
- **API Key Issues**: Return 500 with configuration error message
- **Gemini API Errors**: Handle rate limits, quota exceeded, and service unavailable
- **File System Errors**: Handle missing or corrupted dataset file

### Error Response Format
```json
{
  "error": true,
  "message": "Human-readable error description",
  "code": "ERROR_CODE",
  "details": "Additional technical details if needed"
}
```

## Testing Strategy

### Unit Testing
- **Backend**: Test data loading, IP lookup, prompt generation, and API responses
- **AI Integration**: Mock Gemini API responses for consistent testing
- **Data Validation**: Test edge cases with malformed or missing data

### Integration Testing
- **API Endpoints**: Test full request/response cycles
- **AI Pipeline**: Test end-to-end summarization with real API calls
- **Error Scenarios**: Test various failure modes and error handling

### Manual Testing Scenarios
1. **Happy Path**: Select IP → View data → Generate summary → Review results
2. **Error Cases**: Invalid IP, missing API key, network failures
3. **Edge Cases**: Empty dataset, malformed JSON, API rate limits
4. **UI Responsiveness**: Test on different screen sizes and browsers

### Performance Considerations
- **Caching**: Consider caching AI summaries to reduce API calls
- **Rate Limiting**: Implement client-side throttling for API requests
- **Loading Optimization**: Lazy load data and provide progress indicators
- **Memory Management**: Efficient JSON parsing and data handling

## Security Considerations

### API Security
- **Environment Variables**: Store sensitive API keys securely
- **Input Validation**: Sanitize IP address inputs to prevent injection
- **CORS Configuration**: Properly configure cross-origin requests
- **Rate Limiting**: Implement basic rate limiting to prevent abuse

### Data Privacy
- **No Persistent Storage**: Avoid storing sensitive host data beyond session
- **API Key Protection**: Never expose API keys in frontend code
- **Logging**: Avoid logging sensitive information in production

## Deployment Architecture

### Development Setup
```
project-root/
├── backend/
│   ├── app.py
│   ├── data_manager.py
│   ├── ai_summarizer.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── data/
│   └── hosts_dataset.json
└── README.md
```

### Technology Stack
- **Backend**: Python 3.8+, Flask, google-generativeai
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **AI**: Google Gemini API
- **Development**: Local development server, environment variables

## Design Decisions and Rationale

### Framework Selection
- **Flask over FastAPI**: Chosen for simplicity and rapid development within the 4-hour constraint. Flask's minimal setup and familiar patterns allow for faster implementation.
- **Vanilla JavaScript over React/Vue**: Eliminates build complexity and dependencies, enabling immediate development and deployment without transpilation steps.
- **File-based Data Storage**: JSON file approach chosen over database for simplicity and to meet the project timeline, avoiding database setup and configuration.

### API Design Choices
- **POST for Summarization**: Used POST instead of GET for `/summarize/<ip>` to accommodate future enhancements like custom prompts or parameters in the request body.
- **Separate Endpoints**: Split data retrieval and summarization into distinct endpoints to enable independent caching strategies and clearer separation of concerns.
- **RESTful Structure**: Follows REST conventions for predictable API behavior and easier testing.

### AI Integration Approach
- **Server-side AI Processing**: Keeps API keys secure and allows for prompt engineering without exposing sensitive logic to the client.
- **Structured Prompting**: Uses template-based prompts for consistency while allowing future customization.

## Assumptions and Constraints

### Technical Assumptions
- Python 3.8+ is available on the target deployment environment
- Network access to Google's Gemini API is available
- The hosts_dataset.json file follows standard Censys data format
- Users have modern web browsers with JavaScript enabled
- GEMINI_API_KEY environment variable can be set by the user

### Project Constraints
- **Time Limit**: 4-hour development window requires prioritizing core functionality over advanced features
- **Simplicity**: No authentication, user management, or persistent storage to maintain project scope
- **Single User**: Designed for single-user operation without concurrent access considerations
- **Development Focus**: Optimized for demonstration and learning rather than production deployment

### Data Constraints
- Dataset size assumed to be manageable in memory (< 100MB)
- IP addresses in dataset are assumed to be valid IPv4 format
- Host data structure follows consistent schema across all entries

## Future Enhancements

### Performance Optimizations
- **Caching Layer**: Implement Redis or in-memory caching for AI summaries to avoid redundant LLM calls
- **Lazy Loading**: Load host data on-demand rather than loading entire dataset at startup
- **Pagination**: Add pagination for large datasets to improve initial load times
- **Background Processing**: Queue summarization requests for better user experience

### User Experience Improvements
- **Progress Indicators**: Add loading spinners and progress bars for long-running operations
- **Search Functionality**: Enable IP address search and filtering in the dropdown
- **Export Features**: Allow users to export summaries as PDF or text files
- **Comparison View**: Side-by-side comparison of multiple host summaries

### Advanced Features
- **Bulk Summarization**: Process and summarize all hosts at once with batch operations
- **Custom Prompts**: Allow users to customize AI prompts for different analysis perspectives
- **Historical Tracking**: Store and track changes in host data over time
- **Risk Scoring**: Implement numerical risk scoring alongside text summaries
- **Integration APIs**: Connect with other security tools and SIEM systems

### Security Enhancements
- **Authentication**: Add user authentication and session management
- **Rate Limiting**: Implement API rate limiting and quota management
- **Audit Logging**: Track user actions and API usage for security monitoring
- **Data Encryption**: Encrypt sensitive data at rest and in transit

### Deployment Improvements
- **Containerization**: Docker containers for consistent deployment across environments
- **Cloud Deployment**: Support for AWS, GCP, or Azure deployment
- **Configuration Management**: Environment-specific configuration files
- **Monitoring**: Application performance monitoring and alerting