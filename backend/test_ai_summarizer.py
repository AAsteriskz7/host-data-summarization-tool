import unittest
from unittest.mock import Mock, patch, MagicMock
import os
import json
from ai_summarizer import AISummarizer


class TestAISummarizer(unittest.TestCase):
    """Unit tests for AISummarizer class with mocked Gemini API responses."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.test_api_key = "test_api_key_12345"
        
        # Sample host data for testing
        self.sample_host_data = {
            "ip": "192.168.1.100",
            "location": {
                "country": "United States",
                "city": "New York",
                "coordinates": [40.7128, -74.0060]
            },
            "services": [
                {
                    "port": 80,
                    "protocol": "tcp",
                    "service_name": "http",
                    "banner": "Apache/2.4.41"
                },
                {
                    "port": 443,
                    "protocol": "tcp",
                    "service_name": "https",
                    "banner": "nginx/1.18.0"
                }
            ],
            "software": [
                {
                    "product": "Apache HTTP Server",
                    "version": "2.4.41",
                    "vendor": "Apache Software Foundation"
                },
                {
                    "product": "OpenSSL",
                    "version": "1.1.1",
                    "vendor": "OpenSSL Project"
                }
            ],
            "vulnerabilities": [
                {
                    "cve": "CVE-2021-44228",
                    "severity": "Critical",
                    "description": "Log4j Remote Code Execution vulnerability"
                },
                {
                    "cve": "CVE-2021-45046",
                    "severity": "High",
                    "description": "Log4j Denial of Service vulnerability"
                }
            ]
        }
        
        self.minimal_host_data = {
            "ip": "10.0.0.1"
        }
        
        self.empty_host_data = {
            "ip": "172.16.0.1",
            "location": {},
            "services": [],
            "software": [],
            "vulnerabilities": []
        }
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_init_with_api_key(self, mock_model, mock_configure):
        """Test AISummarizer initialization with provided API key."""
        summarizer = AISummarizer(api_key=self.test_api_key)
        
        mock_configure.assert_called_once_with(api_key=self.test_api_key)
        mock_model.assert_called_once()
        self.assertEqual(summarizer.api_key, self.test_api_key)
    
    @patch.dict(os.environ, {'GEMINI_API_KEY': 'env_test_key'})
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_init_with_env_variable(self, mock_model, mock_configure):
        """Test AISummarizer initialization with environment variable."""
        summarizer = AISummarizer()
        
        mock_configure.assert_called_once_with(api_key='env_test_key')
        mock_model.assert_called_once()
        self.assertEqual(summarizer.api_key, 'env_test_key')
    
    @patch.dict(os.environ, {}, clear=True)
    def test_init_without_api_key_raises_error(self):
        """Test that initialization without API key raises ValueError."""
        with self.assertRaises(ValueError) as context:
            AISummarizer()
        
        self.assertIn("Gemini API key is required", str(context.exception))
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_create_prompt_with_full_data(self, mock_model, mock_configure):
        """Test prompt creation with complete host data."""
        summarizer = AISummarizer(api_key=self.test_api_key)
        prompt = summarizer.create_prompt(self.sample_host_data)
        
        # Verify prompt contains key information
        self.assertIn("192.168.1.100", prompt)
        self.assertIn("New York, United States", prompt)
        self.assertIn("Port 80/tcp - http", prompt)
        self.assertIn("Apache HTTP Server 2.4.41", prompt)
        self.assertIn("CVE-2021-44228", prompt)
        self.assertIn("Critical", prompt)
        self.assertIn("cybersecurity analyst", prompt)
        self.assertIn("Overall security assessment", prompt)
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_create_prompt_with_minimal_data(self, mock_model, mock_configure):
        """Test prompt creation with minimal host data."""
        summarizer = AISummarizer(api_key=self.test_api_key)
        prompt = summarizer.create_prompt(self.minimal_host_data)
        
        # Verify prompt handles missing data gracefully
        self.assertIn("10.0.0.1", prompt)
        self.assertIn("Unknown", prompt)  # Location should be Unknown
        self.assertIn("No services detected", prompt)
        self.assertIn("No software detected", prompt)
        self.assertIn("No known vulnerabilities", prompt)
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_create_prompt_with_empty_data(self, mock_model, mock_configure):
        """Test prompt creation with empty arrays and objects."""
        summarizer = AISummarizer(api_key=self.test_api_key)
        prompt = summarizer.create_prompt(self.empty_host_data)
        
        # Verify prompt handles empty data gracefully
        self.assertIn("172.16.0.1", prompt)
        self.assertIn("No services detected", prompt)
        self.assertIn("No software detected", prompt)
        self.assertIn("No known vulnerabilities", prompt)
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_format_location(self, mock_model, mock_configure):
        """Test location formatting method."""
        summarizer = AISummarizer(api_key=self.test_api_key)
        
        # Test with full location data
        location_data = {
            "city": "San Francisco",
            "country": "United States",
            "coordinates": [37.7749, -122.4194]
        }
        result = summarizer._format_location(location_data)
        self.assertEqual(result, "San Francisco, United States (37.7749, -122.4194)")
        
        # Test with partial data
        partial_location = {"country": "Canada"}
        result = summarizer._format_location(partial_location)
        self.assertEqual(result, "Canada")
        
        # Test with empty data
        result = summarizer._format_location({})
        self.assertEqual(result, "Unknown")
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_format_services(self, mock_model, mock_configure):
        """Test services formatting method."""
        summarizer = AISummarizer(api_key=self.test_api_key)
        
        services = [
            {"port": 22, "protocol": "tcp", "service_name": "ssh", "banner": "OpenSSH_8.0"},
            {"port": 80, "protocol": "tcp", "service_name": "http"}
        ]
        
        result = summarizer._format_services(services)
        self.assertIn("Port 22/tcp - ssh", result)
        self.assertIn("OpenSSH_8.0", result)
        self.assertIn("Port 80/tcp - http", result)
        
        # Test with empty services
        result = summarizer._format_services([])
        self.assertEqual(result, "No services detected")
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_format_vulnerabilities_with_high_severity(self, mock_model, mock_configure):
        """Test vulnerabilities formatting with high severity detection."""
        summarizer = AISummarizer(api_key=self.test_api_key)
        
        vulns = [
            {"cve": "CVE-2021-44228", "severity": "Critical", "description": "Log4j RCE"},
            {"cve": "CVE-2021-45046", "severity": "High", "description": "Log4j DoS"},
            {"cve": "CVE-2021-12345", "severity": "Medium", "description": "Some other vuln"}
        ]
        
        result = summarizer._format_vulnerabilities(vulns)
        self.assertIn("⚠️  2 HIGH/CRITICAL", result)  # Should detect 2 high/critical vulns
        self.assertIn("CVE-2021-44228 (Critical)", result)
        self.assertIn("Log4j RCE", result)
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_generate_summary_success(self, mock_model, mock_configure):
        """Test successful summary generation with mocked API response."""
        # Mock the model and response
        mock_response = Mock()
        mock_response.text = "This host presents a HIGH security risk due to critical Log4j vulnerabilities. Immediate patching required."
        mock_response.prompt_feedback = None
        
        mock_model_instance = Mock()
        mock_model_instance.generate_content.return_value = mock_response
        mock_model.return_value = mock_model_instance
        
        summarizer = AISummarizer(api_key=self.test_api_key)
        result = summarizer.generate_summary(self.sample_host_data)
        
        self.assertEqual(result, "This host presents a HIGH security risk due to critical Log4j vulnerabilities. Immediate patching required.")
        mock_model_instance.generate_content.assert_called_once()
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_generate_summary_empty_response(self, mock_model, mock_configure):
        """Test handling of empty API response."""
        # Mock empty response
        mock_response = Mock()
        mock_response.text = None
        mock_response.prompt_feedback = None
        
        mock_model_instance = Mock()
        mock_model_instance.generate_content.return_value = mock_response
        mock_model.return_value = mock_model_instance
        
        summarizer = AISummarizer(api_key=self.test_api_key)
        
        with self.assertRaises(Exception) as context:
            summarizer.generate_summary(self.sample_host_data)
        
        self.assertIn("No content generated", str(context.exception))
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_generate_summary_api_key_error(self, mock_model, mock_configure):
        """Test handling of API key errors."""
        mock_model_instance = Mock()
        mock_model_instance.generate_content.side_effect = Exception("Invalid API key")
        mock_model.return_value = mock_model_instance
        
        summarizer = AISummarizer(api_key=self.test_api_key)
        
        with self.assertRaises(Exception) as context:
            summarizer.generate_summary(self.sample_host_data)
        
        self.assertIn("Invalid or missing Gemini API key", str(context.exception))
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_generate_summary_quota_error(self, mock_model, mock_configure):
        """Test handling of quota exceeded errors."""
        mock_model_instance = Mock()
        mock_model_instance.generate_content.side_effect = Exception("Quota exceeded")
        mock_model.return_value = mock_model_instance
        
        summarizer = AISummarizer(api_key=self.test_api_key)
        
        with self.assertRaises(Exception) as context:
            summarizer.generate_summary(self.sample_host_data)
        
        self.assertIn("quota exceeded or rate limit", str(context.exception))
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_generate_summary_invalid_input(self, mock_model, mock_configure):
        """Test handling of invalid input data."""
        summarizer = AISummarizer(api_key=self.test_api_key)
        
        # Test with non-dict input
        with self.assertRaises(ValueError) as context:
            summarizer.generate_summary("not a dict")
        self.assertIn("must be a dictionary", str(context.exception))
        
        # Test with empty dict
        with self.assertRaises(ValueError) as context:
            summarizer.generate_summary({})
        self.assertIn("cannot be empty", str(context.exception))
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_test_connection_success(self, mock_model, mock_configure):
        """Test successful connection test."""
        mock_response = Mock()
        mock_response.text = "Connection successful - API is working"
        
        mock_model_instance = Mock()
        mock_model_instance.generate_content.return_value = mock_response
        mock_model.return_value = mock_model_instance
        
        summarizer = AISummarizer(api_key=self.test_api_key)
        result = summarizer.test_connection()
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('successful', result['message'])
        self.assertIn('Connection successful', result['response'])
    
    @patch('ai_summarizer.genai.configure')
    @patch('ai_summarizer.genai.GenerativeModel')
    def test_test_connection_failure(self, mock_model, mock_configure):
        """Test connection test failure."""
        mock_model_instance = Mock()
        mock_model_instance.generate_content.side_effect = Exception("Network error")
        mock_model.return_value = mock_model_instance
        
        summarizer = AISummarizer(api_key=self.test_api_key)
        result = summarizer.test_connection()
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('connection failed', result['message'])
        self.assertIn('Network error', result['message'])
        self.assertIsNone(result['response'])


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)