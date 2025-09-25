import os
import json
from typing import Dict, Optional
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold


class AISummarizer:
    """
    Handles AI-powered summarization of Censys host data using Google's Gemini API.
    Provides cybersecurity-focused analysis and threat assessment.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize AISummarizer with Gemini API configuration.
        
        Args:
            api_key: Google Gemini API key. If None, reads from GEMINI_API_KEY environment variable.
            
        Raises:
            ValueError: If API key is not provided or found in environment
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        
        if not self.api_key:
            raise ValueError("Gemini API key is required. Set GEMINI_API_KEY environment variable or provide api_key parameter.")
        
        # Configure Gemini API
        genai.configure(api_key=self.api_key)
        
        # Initialize the model with safety settings for cybersecurity content
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            safety_settings={
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
            }
        )
    
    def create_prompt(self, host_data: Dict) -> str:
        """
        Create a structured prompt for cybersecurity analysis of host data.
        
        Args:
            host_data: Dictionary containing host information from Censys dataset
            
        Returns:
            str: Formatted prompt for AI analysis
        """
        # Extract key information from host data
        ip = host_data.get('ip', 'Unknown')
        
        # Extract location information
        location_data = host_data.get('location', {})
        location = self._format_location(location_data)
        
        # Extract and format services
        services_data = host_data.get('services', [])
        services = self._format_services(services_data)
        
        # Extract and format software information
        software_data = host_data.get('software', [])
        software = self._format_software(software_data)
        
        # Extract and format vulnerabilities
        vulnerabilities_data = host_data.get('vulnerabilities', [])
        vulnerabilities = self._format_vulnerabilities(vulnerabilities_data)
        
        # Create structured prompt
        prompt = f"""You are a cybersecurity analyst reviewing host information. Analyze the following data and provide a concise professional summary highlighting critical security information:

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

Keep the summary under 200 words and focus on actionable insights. Be specific about security implications and prioritize the most critical issues."""

        return prompt
    
    def _format_location(self, location_data: Dict) -> str:
        """Format location information for the prompt."""
        if not location_data:
            return "Unknown"
        
        parts = []
        if 'city' in location_data:
            parts.append(location_data['city'])
        if 'country' in location_data:
            parts.append(location_data['country'])
        
        location_str = ", ".join(parts) if parts else "Unknown"
        
        if 'coordinates' in location_data and isinstance(location_data['coordinates'], list):
            coords = location_data['coordinates']
            if len(coords) >= 2:
                location_str += f" ({coords[0]}, {coords[1]})"
        
        return location_str
    
    def _format_services(self, services_data: list) -> str:
        """Format services information for the prompt."""
        if not services_data:
            return "No services detected"
        
        service_lines = []
        for service in services_data[:10]:  # Limit to first 10 services
            if isinstance(service, dict):
                port = service.get('port', 'Unknown')
                protocol = service.get('protocol', 'Unknown')
                service_name = service.get('service_name', 'Unknown')
                banner = service.get('banner', '')
                
                service_line = f"Port {port}/{protocol} - {service_name}"
                if banner and len(banner) < 100:  # Include short banners
                    service_line += f" ({banner[:50]}{'...' if len(banner) > 50 else ''})"
                
                service_lines.append(service_line)
        
        if len(services_data) > 10:
            service_lines.append(f"... and {len(services_data) - 10} more services")
        
        return "\n".join(service_lines) if service_lines else "No services detected"
    
    def _format_software(self, software_data: list) -> str:
        """Format software information for the prompt."""
        if not software_data:
            return "No software detected"
        
        software_lines = []
        for software in software_data[:15]:  # Limit to first 15 software entries
            if isinstance(software, dict):
                product = software.get('product', 'Unknown')
                version = software.get('version', '')
                vendor = software.get('vendor', '')
                
                software_line = product
                if version:
                    software_line += f" {version}"
                if vendor:
                    software_line += f" ({vendor})"
                
                software_lines.append(software_line)
        
        if len(software_data) > 15:
            software_lines.append(f"... and {len(software_data) - 15} more software packages")
        
        return "\n".join(software_lines) if software_lines else "No software detected"
    
    def _format_vulnerabilities(self, vulnerabilities_data: list) -> str:
        """Format vulnerabilities information for the prompt."""
        if not vulnerabilities_data:
            return "No known vulnerabilities"
        
        vuln_lines = []
        high_severity_count = 0
        
        for vuln in vulnerabilities_data[:20]:  # Limit to first 20 vulnerabilities
            if isinstance(vuln, dict):
                cve = vuln.get('cve', 'Unknown')
                severity = vuln.get('severity', 'Unknown')
                description = vuln.get('description', '')
                
                if severity.lower() in ['high', 'critical']:
                    high_severity_count += 1
                
                vuln_line = f"{cve} ({severity})"
                if description and len(description) < 100:
                    vuln_line += f" - {description[:80]}{'...' if len(description) > 80 else ''}"
                
                vuln_lines.append(vuln_line)
        
        if len(vulnerabilities_data) > 20:
            vuln_lines.append(f"... and {len(vulnerabilities_data) - 20} more vulnerabilities")
        
        if high_severity_count > 0:
            vuln_lines.insert(0, f"⚠️  {high_severity_count} HIGH/CRITICAL severity vulnerabilities detected!")
        
        return "\n".join(vuln_lines) if vuln_lines else "No known vulnerabilities"
    
    def generate_summary(self, host_data: Dict) -> str:
        """
        Generate AI-powered cybersecurity summary for host data.
        
        Args:
            host_data: Dictionary containing host information from Censys dataset
            
        Returns:
            str: AI-generated cybersecurity summary
            
        Raises:
            ValueError: If host_data is invalid
            Exception: For API errors or other failures
        """
        if not isinstance(host_data, dict):
            raise ValueError("host_data must be a dictionary")
        
        if not host_data:
            raise ValueError("host_data cannot be empty")
        
        try:
            # Create the prompt
            prompt = self.create_prompt(host_data)
            
            # Generate content using Gemini API
            response = self.model.generate_content(prompt)
            
            # Check if response was blocked or failed
            if not response.text:
                if response.prompt_feedback:
                    feedback = response.prompt_feedback
                    if feedback.block_reason:
                        raise Exception(f"Content generation blocked: {feedback.block_reason}")
                
                raise Exception("No content generated by AI model")
            
            return response.text.strip()
            
        except Exception as e:
            # Handle specific Gemini API errors
            error_message = str(e).lower()
            
            if 'api key' in error_message or 'authentication' in error_message:
                raise Exception("Invalid or missing Gemini API key. Please check your GEMINI_API_KEY environment variable.")
            elif 'quota' in error_message or 'rate limit' in error_message:
                raise Exception("Gemini API quota exceeded or rate limit reached. Please try again later.")
            elif 'network' in error_message or 'connection' in error_message:
                raise Exception("Network error connecting to Gemini API. Please check your internet connection.")
            else:
                raise Exception(f"Gemini API error: {str(e)}")
    
    def test_connection(self) -> Dict:
        """
        Test the connection to Gemini API with a simple request.
        
        Returns:
            Dict: Test result with status and details
        """
        try:
            test_prompt = "Respond with 'Connection successful' if you can read this message."
            response = self.model.generate_content(test_prompt)
            
            if response.text and 'successful' in response.text.lower():
                return {
                    'status': 'success',
                    'message': 'Gemini API connection successful',
                    'response': response.text.strip()
                }
            else:
                return {
                    'status': 'warning',
                    'message': 'Gemini API responded but with unexpected content',
                    'response': response.text.strip() if response.text else 'No response'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Gemini API connection failed: {str(e)}',
                'response': None
            }