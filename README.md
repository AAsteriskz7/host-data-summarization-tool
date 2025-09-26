# Censys Host Summarizer

A full-stack AI-powered cybersecurity tool that analyzes Censys host data and provides intelligent security summaries using Google's Gemini API. The application features a Python Flask backend with AI integration and a responsive HTML/JavaScript frontend for intuitive host data exploration and analysis.

## Features

- **AI-Powered Analysis**: Leverages Google Gemini API for professional cybersecurity assessments
- **Interactive Interface**: User-friendly dropdown selection and real-time data visualization
- **Comprehensive Coverage**: Analyzes services, software, vulnerabilities, and location data
- **Professional Summaries**: Generates concise, actionable security insights under 200 words
- **Error Handling**: Robust error management with user-friendly feedback
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Project Structure

```
censys-host-summarizer/
├── backend/                    # Python Flask API server
│   ├── app.py                 # Main Flask application
│   ├── data_manager.py        # JSON data handling
│   ├── ai_summarizer.py       # Gemini API integration
│   ├── requirements.txt       # Python dependencies
│   ├── test_data_manager.py   # Data manager unit tests
│   └── test_ai_summarizer.py  # AI summarizer unit tests
├── frontend/                   # HTML/CSS/JavaScript client
│   ├── index.html             # Main application interface
│   ├── style.css              # Application styling
│   └── script.js              # Frontend logic and API calls
├── data/                       # Host dataset storage
│   └── hosts_dataset.json     # Censys host data
├── .env                       # Environment variables
└── README.md                  # This documentation
```

## Prerequisites

- **Python 3.8+**: Download from [python.org](https://www.python.org/downloads/)
- **Google Gemini API Key**: Get from [Google AI Studio](https://makersuite.google.com/app/apikey)
- **Modern Web Browser**: Chrome, Firefox, Safari, or Edge
- **Internet Connection**: Required for AI API calls

## Windows Setup Instructions

### Step 1: Install Python

1. Download Python 3.8+ from [python.org](https://www.python.org/downloads/windows/)
2. Run the installer and **check "Add Python to PATH"**
3. Verify installation by opening Command Prompt and running:
   ```cmd
   python --version
   pip --version
   ```

### Step 2: Clone or Download the Project

```cmd
# If using Git
git clone <repository-url>
cd censys-host-summarizer

# Or download and extract the ZIP file
```

### Step 3: Set Up Python Virtual Environment

```cmd
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# You should see (venv) in your command prompt
```

### Step 4: Install Python Dependencies

```cmd
# Navigate to backend directory
cd backend

# Install required packages
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

1. **Get Gemini API Key**:
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Sign in with your Google account
   - Click "Create API Key"
   - Copy the generated API key

2. **Set Environment Variable**:
   - Open the `.env` file in the project root
   - Replace the placeholder with your actual API key:
     ```
     GEMINI_API_KEY=your_actual_api_key_here
     ```

### Step 6: Verify Data File

Ensure `data/hosts_dataset.json` exists and contains valid Censys host data. The file should contain an array of host objects with the following structure:

```json
[
  {
    "ip": "192.168.1.1",
    "location": {
      "country": "United States",
      "city": "New York"
    },
    "services": [
      {
        "port": 80,
        "protocol": "tcp",
        "service_name": "http"
      }
    ],
    "software": [
      {
        "product": "Apache",
        "version": "2.4.41"
      }
    ],
    "vulnerabilities": [
      {
        "cve": "CVE-2021-44228",
        "severity": "Critical"
      }
    ]
  }
]
```

### Step 7: Start the Application

1. **Start the Backend Server**:
   ```cmd
   # From the backend directory
   python app.py
   ```
   
   You should see:
   ```
   AI Summarizer initialized successfully
   * Running on all addresses (0.0.0.0)
   * Running on http://127.0.0.1:5000
   * Running on http://[your-ip]:5000
   ```

2. **Open the Frontend**:
   - Open `frontend/index.html` in your web browser
   - Or navigate to the frontend directory and double-click `index.html`

## Environment Variables

The application requires the following environment variables:

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `GEMINI_API_KEY` | Yes | Google Gemini API key for AI summarization | `AIzaSyC...` |
| `FLASK_ENV` | No | Flask environment mode | `development` |
| `FLASK_DEBUG` | No | Enable Flask debug mode | `True` |

### Setting Environment Variables on Windows

**Method 1: Using .env file (Recommended)**
```
GEMINI_API_KEY=your_api_key_here
FLASK_ENV=development
FLASK_DEBUG=True
```

**Method 2: Command Prompt**
```cmd
set GEMINI_API_KEY=your_api_key_here
```

**Method 3: PowerShell**
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

**Method 4: System Environment Variables**
1. Right-click "This PC" → Properties
2. Click "Advanced system settings"
3. Click "Environment Variables"
4. Under "User variables", click "New"
5. Variable name: `GEMINI_API_KEY`
6. Variable value: Your API key

## Manual Testing Instructions

### Test 1: Application Startup

1. **Start Backend**:
   ```cmd
   cd backend
   python app.py
   ```
   
2. **Verify Backend Health**:
   - Open browser to `http://localhost:5000`
   - Should see JSON response with status "running"
   - Check `api_key_configured: true`

3. **Open Frontend**:
   - Open `frontend/index.html` in browser
   - Page should load without errors
   - Check browser console (F12) for any JavaScript errors

**Expected Results**:
- Backend starts without errors
- Health check returns success
- Frontend loads with dropdown and buttons visible

### Test 2: Data Loading and Host Selection

1. **Test Host List Loading**:
   - Refresh the frontend page
   - Dropdown should populate with IP addresses
   - Check browser Network tab (F12) for successful API calls

2. **Test Host Selection**:
   - Select an IP address from dropdown
   - Raw host data should appear in the "Host Data" section
   - Data should be properly formatted JSON

3. **Test Multiple Selections**:
   - Try selecting different IP addresses
   - Each selection should update the displayed data
   - No errors should appear in console

**Expected Results**:
- Dropdown populates with available IPs
- Selecting IP displays corresponding host data
- Data updates correctly for different selections

### Test 3: AI Summarization

1. **Test Summary Generation**:
   - Select an IP address
   - Click "Generate Summary" button
   - Button should show loading state
   - Summary should appear in "AI Summary" section

2. **Test Summary Content**:
   - Summary should be under 200 words
   - Should include security assessment (Low/Medium/High risk)
   - Should mention key security concerns
   - Should provide recommended actions

3. **Test Multiple Summaries**:
   - Generate summaries for different hosts
   - Each should be unique and relevant to the host data
   - Previous summaries should be replaced

**Expected Results**:
- Summary generates successfully
- Content is relevant and professional
- Loading states work correctly
- No API errors occur

### Test 4: Error Handling

1. **Test Missing API Key**:
   - Stop the backend
   - Remove or comment out `GEMINI_API_KEY` in `.env`
   - Restart backend
   - Try to generate summary
   - Should show appropriate error message

2. **Test Invalid IP Selection**:
   - Manually modify dropdown HTML to include invalid IP
   - Select invalid IP
   - Should show "Host not found" error

3. **Test Network Issues**:
   - Disconnect internet
   - Try to generate summary
   - Should show network error message

**Expected Results**:
- Clear error messages for each scenario
- Application doesn't crash
- User can recover from errors

### Test 5: Cross-Browser Compatibility

Test the application in multiple browsers:

1. **Chrome/Chromium**:
   - All features should work
   - Check console for any warnings

2. **Firefox**:
   - Verify dropdown functionality
   - Test API calls and responses

3. **Edge**:
   - Confirm styling appears correctly
   - Test all interactive elements

**Expected Results**:
- Consistent behavior across browsers
- No browser-specific errors
- Responsive design works on different screen sizes

### Test 6: Performance and Edge Cases

1. **Test Large Dataset**:
   - Use dataset with 50+ hosts
   - Verify dropdown loads quickly
   - Check memory usage in browser

2. **Test Long Summaries**:
   - Find hosts with many vulnerabilities
   - Verify summaries stay under 200 words
   - Check for proper truncation

3. **Test Rapid Clicks**:
   - Click "Generate Summary" multiple times quickly
   - Should handle concurrent requests gracefully
   - No duplicate summaries should appear

**Expected Results**:
- Good performance with larger datasets
- Proper handling of edge cases
- No memory leaks or crashes

## AI Techniques and Prompt Engineering

### AI Integration Architecture

The application uses Google's Gemini 1.5 Flash model for cybersecurity analysis through a sophisticated prompt engineering approach:

#### 1. Structured Data Extraction

The `AISummarizer` class processes raw Censys data through specialized formatting methods:

- **Location Formatting**: Combines city, country, and coordinates into readable format
- **Service Analysis**: Extracts port, protocol, service name, and banner information
- **Software Inventory**: Catalogs detected software with versions and vendors
- **Vulnerability Assessment**: Prioritizes high/critical severity issues

#### 2. Prompt Engineering Strategy

**Template-Based Approach**:
```python
prompt = f"""You are a cybersecurity analyst reviewing host information. 
Analyze the following data and provide a concise professional summary 
highlighting critical security information:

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

Keep the summary under 200 words and focus on actionable insights."""
```

**Key Design Principles**:
- **Role Definition**: Establishes AI as cybersecurity expert
- **Structured Input**: Organizes data into logical categories
- **Clear Requirements**: Specifies output format and length
- **Action-Oriented**: Emphasizes practical recommendations

#### 3. Content Safety Configuration

The application configures Gemini's safety settings to allow cybersecurity content:

```python
safety_settings={
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
}
```

This ensures vulnerability and threat information isn't blocked by content filters.

#### 4. Data Preprocessing Techniques

**Service Prioritization**:
- Limits to first 10 services to avoid token limits
- Includes banner information for context
- Highlights unusual or high-risk services

**Vulnerability Highlighting**:
- Counts and flags high/critical severity issues
- Provides CVE identifiers and descriptions
- Prioritizes most dangerous vulnerabilities first

**Software Analysis**:
- Catalogs up to 15 software packages
- Includes version information for vulnerability correlation
- Groups by vendor when relevant

#### 5. Error Handling and Resilience

**API Error Classification**:
- Authentication errors (401)
- Rate limiting (429)
- Network issues (502)
- General API failures (500)

**Graceful Degradation**:
- Continues operation without AI when API unavailable
- Provides clear error messages to users
- Maintains core functionality (data viewing)

### Prompt Optimization Techniques

1. **Context Window Management**: Limits data size to stay within token limits
2. **Structured Output**: Requests specific format for consistent results
3. **Domain Expertise**: Uses cybersecurity terminology and frameworks
4. **Brevity Constraints**: 200-word limit ensures focused, actionable content
5. **Risk Categorization**: Standardized Low/Medium/High risk assessment

## Troubleshooting Guide

### Common Issues and Solutions

#### 1. "GEMINI_API_KEY environment variable not set"

**Problem**: Backend starts but AI summarization fails

**Solutions**:
1. **Check .env file**:
   ```
   # Verify .env file exists in project root
   # Ensure no spaces around the equals sign
   GEMINI_API_KEY=your_actual_key_here
   ```

2. **Verify API key validity**:
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Generate a new API key if needed
   - Copy the complete key without extra characters

3. **Restart the backend**:
   ```cmd
   # Stop the server (Ctrl+C)
   # Restart
   python app.py
   ```

#### 2. "Failed to load host data"

**Problem**: Dropdown doesn't populate with IP addresses

**Solutions**:
1. **Check data file**:
   ```cmd
   # Verify file exists
   dir data\hosts_dataset.json
   
   # Check file size (should not be 0 bytes)
   ```

2. **Validate JSON format**:
   - Open `data/hosts_dataset.json` in text editor
   - Ensure valid JSON syntax (use online JSON validator)
   - Verify array structure with host objects

3. **Check file permissions**:
   - Ensure the file is readable
   - Try moving to a different location if needed

#### 3. "Host not found for IP address"

**Problem**: Selected IP returns 404 error

**Solutions**:
1. **Refresh host list**:
   - Reload the frontend page
   - Check if IP still exists in dropdown

2. **Verify data consistency**:
   - Ensure all hosts in dataset have valid IP fields
   - Check for duplicate or malformed IP addresses

#### 4. "AI summarization not available"

**Problem**: Summary button shows service unavailable

**Solutions**:
1. **Check API key configuration**:
   ```cmd
   # Test API key manually
   curl -H "Content-Type: application/json" -d '{"contents":[{"parts":[{"text":"test"}]}]}' "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key=YOUR_API_KEY"
   ```

2. **Verify internet connection**:
   - Test general internet connectivity
   - Check if corporate firewall blocks Google APIs

3. **Check API quotas**:
   - Visit [Google Cloud Console](https://console.cloud.google.com/)
   - Check API usage and quotas
   - Verify billing is enabled if required

#### 5. "Network error connecting to Gemini API"

**Problem**: Intermittent connection failures

**Solutions**:
1. **Check network stability**:
   - Test with other online services
   - Try from different network if possible

2. **Implement retry logic** (for developers):
   ```python
   import time
   import random
   
   def retry_api_call(func, max_retries=3):
       for attempt in range(max_retries):
           try:
               return func()
           except Exception as e:
               if attempt == max_retries - 1:
                   raise e
               time.sleep(random.uniform(1, 3))
   ```

#### 6. Frontend Issues

**Problem**: Page loads but functionality doesn't work

**Solutions**:
1. **Check browser console**:
   - Press F12 to open developer tools
   - Look for JavaScript errors in Console tab
   - Check Network tab for failed API calls

2. **Verify backend connection**:
   - Ensure backend is running on port 5000
   - Test direct API access: `http://localhost:5000/api/hosts`

3. **Clear browser cache**:
   - Hard refresh: Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)
   - Clear browser cache and cookies

4. **Check CORS issues**:
   - Verify flask-cors is installed
   - Check browser console for CORS errors

#### 7. Python Environment Issues

**Problem**: Import errors or missing modules

**Solutions**:
1. **Verify virtual environment**:
   ```cmd
   # Check if virtual environment is activated
   # Should see (venv) in command prompt
   
   # If not activated:
   venv\Scripts\activate
   ```

2. **Reinstall dependencies**:
   ```cmd
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Check Python version**:
   ```cmd
   python --version
   # Should be 3.8 or higher
   ```

#### 8. Performance Issues

**Problem**: Slow response times or timeouts

**Solutions**:
1. **Optimize dataset size**:
   - Limit hosts_dataset.json to reasonable size (< 1000 hosts)
   - Remove unnecessary fields from host objects

2. **Monitor resource usage**:
   - Check CPU and memory usage
   - Close unnecessary applications

3. **Implement caching** (for developers):
   - Cache AI summaries to avoid repeated API calls
   - Use browser localStorage for temporary data

### Getting Help

If you continue experiencing issues:

1. **Check the logs**:
   - Backend logs appear in the command prompt
   - Browser console shows frontend errors

2. **Verify system requirements**:
   - Python 3.8+
   - All dependencies installed
   - Valid API key
   - Internet connection

3. **Test with minimal data**:
   - Create a small test dataset with 1-2 hosts
   - Verify basic functionality works

4. **Contact support**:
   - Include error messages
   - Describe steps to reproduce
   - Mention your operating system and Python version

## API Documentation

### Base URL
```
http://localhost:5000
```

### Endpoints

#### GET /
Health check endpoint
```json
{
  "status": "running",
  "message": "Censys Host Summarizer API",
  "api_key_configured": true
}
```

#### GET /api/hosts
Returns list of available IP addresses
```json
{
  "ips": ["192.168.1.1", "10.0.0.1", "172.16.0.1"]
}
```

#### GET /api/host/<ip>
Returns raw host data for specific IP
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
Generates AI summary for specific IP
```json
{
  "ip": "192.168.1.1",
  "summary": "This host presents a moderate security risk...",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Future Enhancements

### Performance Optimizations
- **Caching Layer**: Redis integration for AI summary caching
- **Lazy Loading**: On-demand data loading for large datasets
- **Background Processing**: Queue-based summarization for better UX

### User Experience Improvements
- **Search Functionality**: IP address search and filtering
- **Export Features**: PDF/CSV export of summaries
- **Comparison View**: Side-by-side host analysis
- **Dark Mode**: Alternative UI theme

### Advanced Features
- **Bulk Analysis**: Process multiple hosts simultaneously
- **Custom Prompts**: User-defined analysis templates
- **Risk Scoring**: Numerical risk assessment
- **Historical Tracking**: Change detection over time

### Security Enhancements
- **Authentication**: User login and session management
- **Rate Limiting**: API usage controls
- **Audit Logging**: Security event tracking
- **Data Encryption**: Enhanced data protection

## License

This project is provided as-is for educational and demonstration purposes. Please ensure compliance with Google's Gemini API terms of service and any applicable data usage policies.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## Support

For technical support or questions:
- Check the troubleshooting guide above
- Review the API documentation
- Examine the browser console for errors
- Verify all prerequisites are met
