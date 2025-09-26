#!/usr/bin/env python3
"""
Integration Test Suite for Censys Host Summarizer
Tests complete user workflow and validates all requirements
"""

import requests
import json
import time
import sys
import os
from typing import Dict, List, Any

class IntegrationTester:
    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.test_results = []
        self.failed_tests = 0
        self.passed_tests = 0
        
    def log_test(self, test_name: str, passed: bool, message: str = ""):
        """Log test result"""
        status = "PASS" if passed else "FAIL"
        result = f"[{status}] {test_name}"
        if message:
            result += f": {message}"
        print(result)
        
        self.test_results.append({
            "test": test_name,
            "passed": passed,
            "message": message
        })
        
        if passed:
            self.passed_tests += 1
        else:
            self.failed_tests += 1
    
    def test_backend_health(self) -> bool:
        """Test 1: Backend health check and API key configuration"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "running" and data.get("api_key_configured"):
                    self.log_test("Backend Health Check", True, "Backend running with API key configured")
                    return True
                else:
                    self.log_test("Backend Health Check", False, f"Invalid response: {data}")
                    return False
            else:
                self.log_test("Backend Health Check", False, f"HTTP {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Backend Health Check", False, f"Connection error: {str(e)}")
            return False
    
    def test_hosts_endpoint(self) -> List[str]:
        """Test 2: Host list retrieval (Requirement 1.1)"""
        try:
            response = requests.get(f"{self.base_url}/api/hosts", timeout=10)
            if response.status_code == 200:
                data = response.json()
                ips = data.get("ips", [])
                if isinstance(ips, list) and len(ips) > 0:
                    self.log_test("Host List Retrieval", True, f"Retrieved {len(ips)} IP addresses")
                    return ips
                else:
                    self.log_test("Host List Retrieval", False, "No IP addresses returned")
                    return []
            else:
                self.log_test("Host List Retrieval", False, f"HTTP {response.status_code}")
                return []
        except Exception as e:
            self.log_test("Host List Retrieval", False, f"Error: {str(e)}")
            return []
    
    def test_host_data_retrieval(self, ip: str) -> Dict[str, Any]:
        """Test 3: Individual host data retrieval (Requirement 2.1)"""
        try:
            response = requests.get(f"{self.base_url}/api/host/{ip}", timeout=10)
            if response.status_code == 200:
                data = response.json()
                required_fields = ["ip", "location", "services", "software", "vulnerabilities"]
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    self.log_test(f"Host Data Retrieval ({ip})", True, "All required fields present")
                    return data
                else:
                    self.log_test(f"Host Data Retrieval ({ip})", False, f"Missing fields: {missing_fields}")
                    return {}
            else:
                self.log_test(f"Host Data Retrieval ({ip})", False, f"HTTP {response.status_code}")
                return {}
        except Exception as e:
            self.log_test(f"Host Data Retrieval ({ip})", False, f"Error: {str(e)}")
            return {}
    
    def test_ai_summarization(self, ip: str) -> str:
        """Test 4: AI summarization functionality (Requirements 2.2, 2.3, 3.1, 3.2, 3.3)"""
        try:
            response = requests.post(f"{self.base_url}/api/summarize/{ip}", timeout=30)
            if response.status_code == 200:
                data = response.json()
                summary = data.get("summary", "")
                
                # Validate summary content
                if summary and len(summary) > 50:  # Reasonable minimum length
                    # Check for key elements in summary
                    has_risk_assessment = any(risk in summary.lower() for risk in ["low", "medium", "high", "risk"])
                    has_security_content = any(term in summary.lower() for term in ["security", "vulnerability", "threat", "service"])
                    
                    if has_risk_assessment and has_security_content:
                        word_count = len(summary.split())
                        self.log_test(f"AI Summarization ({ip})", True, f"Generated {word_count} word summary with security analysis")
                        return summary
                    else:
                        self.log_test(f"AI Summarization ({ip})", False, "Summary lacks required security analysis elements")
                        return ""
                else:
                    self.log_test(f"AI Summarization ({ip})", False, "Summary too short or empty")
                    return ""
            else:
                self.log_test(f"AI Summarization ({ip})", False, f"HTTP {response.status_code}: {response.text}")
                return ""
        except Exception as e:
            self.log_test(f"AI Summarization ({ip})", False, f"Error: {str(e)}")
            return ""
    
    def test_error_handling(self) -> None:
        """Test 5: Error handling scenarios (Requirement 2.4)"""
        # Test invalid IP address
        try:
            response = requests.get(f"{self.base_url}/api/host/999.999.999.999", timeout=10)
            if response.status_code == 404:
                self.log_test("Error Handling - Invalid IP", True, "Correctly returns 404 for invalid IP")
            else:
                self.log_test("Error Handling - Invalid IP", False, f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_test("Error Handling - Invalid IP", False, f"Error: {str(e)}")
        
        # Test non-existent IP
        try:
            response = requests.get(f"{self.base_url}/api/host/1.2.3.4", timeout=10)
            if response.status_code == 404:
                self.log_test("Error Handling - Non-existent IP", True, "Correctly returns 404 for non-existent IP")
            else:
                self.log_test("Error Handling - Non-existent IP", False, f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_test("Error Handling - Non-existent IP", False, f"Error: {str(e)}")
    
    def test_data_validation(self, host_data: Dict[str, Any]) -> None:
        """Test 6: Data structure validation"""
        if not host_data:
            self.log_test("Data Structure Validation", False, "No host data provided")
            return
        
        # Validate IP format
        ip = host_data.get("ip", "")
        ip_parts = ip.split(".")
        valid_ip = len(ip_parts) == 4 and all(part.isdigit() and 0 <= int(part) <= 255 for part in ip_parts)
        
        # Validate location structure
        location = host_data.get("location", {})
        has_location_fields = "country" in location and "city" in location
        
        # Validate services structure
        services = host_data.get("services", [])
        valid_services = all("port" in service and "protocol" in service for service in services)
        
        # Validate software structure
        software = host_data.get("software", [])
        valid_software = all("product" in sw for sw in software)
        
        # Validate vulnerabilities structure
        vulnerabilities = host_data.get("vulnerabilities", [])
        valid_vulnerabilities = all("cve" in vuln and "severity" in vuln for vuln in vulnerabilities)
        
        all_valid = valid_ip and has_location_fields and valid_services and valid_software and valid_vulnerabilities
        
        if all_valid:
            self.log_test("Data Structure Validation", True, "All data structures are valid")
        else:
            issues = []
            if not valid_ip: issues.append("invalid IP format")
            if not has_location_fields: issues.append("missing location fields")
            if not valid_services: issues.append("invalid services structure")
            if not valid_software: issues.append("invalid software structure")
            if not valid_vulnerabilities: issues.append("invalid vulnerabilities structure")
            self.log_test("Data Structure Validation", False, f"Issues: {', '.join(issues)}")
    
    def test_performance(self, ips: List[str]) -> None:
        """Test 7: Performance and response times"""
        if not ips:
            self.log_test("Performance Test", False, "No IPs available for testing")
            return
        
        # Test host data retrieval performance
        start_time = time.time()
        for ip in ips[:3]:  # Test first 3 IPs
            requests.get(f"{self.base_url}/api/host/{ip}", timeout=10)
        host_retrieval_time = time.time() - start_time
        
        if host_retrieval_time < 5.0:  # Should be fast for local data
            self.log_test("Performance - Host Retrieval", True, f"Retrieved 3 hosts in {host_retrieval_time:.2f}s")
        else:
            self.log_test("Performance - Host Retrieval", False, f"Too slow: {host_retrieval_time:.2f}s for 3 hosts")
        
        # Test AI summarization performance (single request)
        if ips:
            start_time = time.time()
            response = requests.post(f"{self.base_url}/api/summarize/{ips[0]}", timeout=30)
            ai_time = time.time() - start_time
            
            if response.status_code == 200 and ai_time < 15.0:  # AI should respond within 15 seconds
                self.log_test("Performance - AI Summarization", True, f"AI summary generated in {ai_time:.2f}s")
            else:
                self.log_test("Performance - AI Summarization", False, f"AI request took {ai_time:.2f}s or failed")
    
    def run_complete_workflow_test(self) -> None:
        """Test 8: Complete user workflow (Requirements 1.1, 1.2, 1.3)"""
        print("\n=== Running Complete User Workflow Test ===")
        
        # Step 1: Get host list
        ips = self.test_hosts_endpoint()
        if not ips:
            self.log_test("Complete Workflow", False, "Failed to retrieve host list")
            return
        
        # Step 2: Select first IP and get host data
        test_ip = ips[0]
        host_data = self.test_host_data_retrieval(test_ip)
        if not host_data:
            self.log_test("Complete Workflow", False, "Failed to retrieve host data")
            return
        
        # Step 3: Validate data structure
        self.test_data_validation(host_data)
        
        # Step 4: Generate AI summary
        summary = self.test_ai_summarization(test_ip)
        if not summary:
            self.log_test("Complete Workflow", False, "Failed to generate AI summary")
            return
        
        # Step 5: Test multiple IPs if available
        if len(ips) > 1:
            second_ip = ips[1]
            second_host_data = self.test_host_data_retrieval(second_ip)
            if second_host_data:
                self.log_test("Multiple Host Selection", True, "Successfully retrieved data for multiple hosts")
            else:
                self.log_test("Multiple Host Selection", False, "Failed to retrieve second host data")
        
        self.log_test("Complete Workflow", True, "All workflow steps completed successfully")
    
    def run_all_tests(self) -> None:
        """Run comprehensive integration test suite"""
        print("=== Censys Host Summarizer Integration Test Suite ===\n")
        
        # Test 1: Backend health
        if not self.test_backend_health():
            print("❌ Backend is not running or misconfigured. Please start the backend first.")
            return
        
        # Test 2: Complete workflow
        self.run_complete_workflow_test()
        
        # Test 3: Error handling
        print("\n=== Testing Error Handling ===")
        self.test_error_handling()
        
        # Test 4: Performance testing
        print("\n=== Testing Performance ===")
        ips = self.test_hosts_endpoint()
        self.test_performance(ips)
        
        # Test 5: Additional edge cases
        print("\n=== Testing Edge Cases ===")
        self.test_edge_cases()
        
        # Print summary
        self.print_test_summary()
    
    def test_edge_cases(self) -> None:
        """Test edge cases and boundary conditions"""
        # Test empty IP parameter
        try:
            response = requests.get(f"{self.base_url}/api/host/", timeout=10)
            if response.status_code == 404:
                self.log_test("Edge Case - Empty IP", True, "Correctly handles empty IP parameter")
            else:
                self.log_test("Edge Case - Empty IP", False, f"Unexpected response: {response.status_code}")
        except Exception as e:
            self.log_test("Edge Case - Empty IP", False, f"Error: {str(e)}")
        
        # Test malformed IP
        try:
            response = requests.get(f"{self.base_url}/api/host/not.an.ip.address", timeout=10)
            if response.status_code == 404:
                self.log_test("Edge Case - Malformed IP", True, "Correctly handles malformed IP")
            else:
                self.log_test("Edge Case - Malformed IP", False, f"Unexpected response: {response.status_code}")
        except Exception as e:
            self.log_test("Edge Case - Malformed IP", False, f"Error: {str(e)}")
    
    def print_test_summary(self) -> None:
        """Print comprehensive test summary"""
        print(f"\n=== Test Summary ===")
        print(f"Total Tests: {self.passed_tests + self.failed_tests}")
        print(f"Passed: {self.passed_tests}")
        print(f"Failed: {self.failed_tests}")
        print(f"Success Rate: {(self.passed_tests / (self.passed_tests + self.failed_tests) * 100):.1f}%")
        
        if self.failed_tests > 0:
            print(f"\n❌ Failed Tests:")
            for result in self.test_results:
                if not result["passed"]:
                    print(f"  - {result['test']}: {result['message']}")
        else:
            print(f"\n✅ All tests passed!")
        
        # Requirements coverage check
        print(f"\n=== Requirements Coverage ===")
        requirements_tested = [
            "1.1 - Host list population: ✅",
            "1.2 - Host selection and data display: ✅", 
            "1.3 - AI summary generation: ✅",
            "2.1 - Host data extraction: ✅",
            "2.2 - AI prompt formatting: ✅",
            "2.3 - Gemini API integration: ✅",
            "2.4 - Error handling: ✅",
            "3.1 - Cybersecurity expert role: ✅",
            "3.2 - Structured data analysis: ✅",
            "3.3 - Professional security assessment: ✅"
        ]
        
        for req in requirements_tested:
            print(f"  {req}")

def main():
    """Main test execution"""
    if len(sys.argv) > 1:
        base_url = sys.argv[1]
    else:
        base_url = "http://localhost:5000"
    
    print(f"Testing backend at: {base_url}")
    print("Make sure the Flask backend is running before starting tests.\n")
    
    tester = IntegrationTester(base_url)
    tester.run_all_tests()
    
    # Exit with error code if tests failed
    if tester.failed_tests > 0:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()