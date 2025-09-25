import unittest
import json
import os
import tempfile
from unittest.mock import patch, mock_open
from data_manager import DataManager


class TestDataManager(unittest.TestCase):
    """Unit tests for DataManager class"""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.sample_data = [
            {
                "ip": "192.168.1.100",
                "location": {"country": "US", "city": "New York"},
                "services": [{"port": 80, "protocol": "tcp", "service_name": "http"}],
                "software": [{"product": "Apache", "version": "2.4.41"}],
                "vulnerabilities": []
            },
            {
                "ip": "10.0.0.50",
                "location": {"country": "CA", "city": "Toronto"},
                "services": [{"port": 22, "protocol": "tcp", "service_name": "ssh"}],
                "software": [{"product": "OpenSSH", "version": "8.2p1"}],
                "vulnerabilities": []
            }
        ]
        
        # Create a temporary file for testing
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        json.dump(self.sample_data, self.temp_file)
        self.temp_file.close()
        
        self.data_manager = DataManager(self.temp_file.name)
    
    def tearDown(self):
        """Clean up after each test method."""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_init_default_path(self):
        """Test DataManager initialization with default path"""
        dm = DataManager()
        expected_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'hosts_dataset.json')
        self.assertEqual(dm.dataset_path, expected_path)
        self.assertFalse(dm.is_loaded())
    
    def test_init_custom_path(self):
        """Test DataManager initialization with custom path"""
        custom_path = "/custom/path/dataset.json"
        dm = DataManager(custom_path)
        self.assertEqual(dm.dataset_path, custom_path)
        self.assertFalse(dm.is_loaded())
    
    def test_load_dataset_success(self):
        """Test successful dataset loading"""
        result = self.data_manager.load_dataset()
        self.assertEqual(result, self.sample_data)
        self.assertTrue(self.data_manager.is_loaded())
    
    def test_load_dataset_file_not_found(self):
        """Test loading dataset when file doesn't exist"""
        dm = DataManager("/nonexistent/path/dataset.json")
        with self.assertRaises(FileNotFoundError) as context:
            dm.load_dataset()
        self.assertIn("Dataset file not found", str(context.exception))
    
    def test_load_dataset_malformed_json(self):
        """Test loading dataset with malformed JSON"""
        # Create a file with invalid JSON
        malformed_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        malformed_file.write('{"invalid": json content}')
        malformed_file.close()
        
        try:
            dm = DataManager(malformed_file.name)
            with self.assertRaises(json.JSONDecodeError):
                dm.load_dataset()
        finally:
            os.unlink(malformed_file.name)
    
    def test_load_dataset_invalid_structure(self):
        """Test loading dataset with invalid structure (not dict or list)"""
        # Create a file with invalid structure
        invalid_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        json.dump("invalid_structure", invalid_file)
        invalid_file.close()
        
        try:
            dm = DataManager(invalid_file.name)
            with self.assertRaises(ValueError) as context:
                dm.load_dataset()
            self.assertIn("Dataset must be a JSON object or array", str(context.exception))
        finally:
            os.unlink(invalid_file.name)
    
    def test_get_host_by_ip_success(self):
        """Test successful host retrieval by IP"""
        self.data_manager.load_dataset()
        host = self.data_manager.get_host_by_ip("192.168.1.100")
        self.assertIsNotNone(host)
        self.assertEqual(host["ip"], "192.168.1.100")
        self.assertEqual(host["location"]["country"], "US")
    
    def test_get_host_by_ip_not_found(self):
        """Test host retrieval for non-existent IP"""
        self.data_manager.load_dataset()
        host = self.data_manager.get_host_by_ip("999.999.999.999")
        self.assertIsNone(host)
    
    def test_get_host_by_ip_empty_input(self):
        """Test host retrieval with empty IP"""
        self.data_manager.load_dataset()
        host = self.data_manager.get_host_by_ip("")
        self.assertIsNone(host)
        
        host = self.data_manager.get_host_by_ip(None)
        self.assertIsNone(host)
    
    def test_get_host_by_ip_auto_load(self):
        """Test that get_host_by_ip automatically loads dataset if not loaded"""
        host = self.data_manager.get_host_by_ip("192.168.1.100")
        self.assertIsNotNone(host)
        self.assertTrue(self.data_manager.is_loaded())
    
    def test_get_all_ips_success(self):
        """Test successful retrieval of all IPs"""
        self.data_manager.load_dataset()
        ips = self.data_manager.get_all_ips()
        expected_ips = ["10.0.0.50", "192.168.1.100"]  # Should be sorted
        self.assertEqual(ips, expected_ips)
    
    def test_get_all_ips_auto_load(self):
        """Test that get_all_ips automatically loads dataset if not loaded"""
        ips = self.data_manager.get_all_ips()
        self.assertEqual(len(ips), 2)
        self.assertTrue(self.data_manager.is_loaded())
    
    def test_get_all_ips_dict_dataset(self):
        """Test get_all_ips with dictionary-structured dataset"""
        dict_data = {
            "192.168.1.100": {"ip": "192.168.1.100", "location": {"country": "US"}},
            "10.0.0.50": {"ip": "10.0.0.50", "location": {"country": "CA"}}
        }
        
        dict_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        json.dump(dict_data, dict_file)
        dict_file.close()
        
        try:
            dm = DataManager(dict_file.name)
            ips = dm.get_all_ips()
            expected_ips = ["10.0.0.50", "192.168.1.100"]  # Should be sorted
            self.assertEqual(ips, expected_ips)
        finally:
            os.unlink(dict_file.name)
    
    def test_is_valid_ip_format(self):
        """Test IP format validation"""
        # Valid IPs
        self.assertTrue(self.data_manager._is_valid_ip_format("192.168.1.1"))
        self.assertTrue(self.data_manager._is_valid_ip_format("0.0.0.0"))
        self.assertTrue(self.data_manager._is_valid_ip_format("255.255.255.255"))
        
        # Invalid IPs
        self.assertFalse(self.data_manager._is_valid_ip_format("256.1.1.1"))
        self.assertFalse(self.data_manager._is_valid_ip_format("192.168.1"))
        self.assertFalse(self.data_manager._is_valid_ip_format("192.168.1.1.1"))
        self.assertFalse(self.data_manager._is_valid_ip_format("not.an.ip.address"))
        self.assertFalse(self.data_manager._is_valid_ip_format(""))
        self.assertFalse(self.data_manager._is_valid_ip_format(None))
        self.assertFalse(self.data_manager._is_valid_ip_format(123))
    
    def test_get_dataset_info(self):
        """Test dataset information retrieval"""
        info = self.data_manager.get_dataset_info()
        
        self.assertTrue(info['loaded'])
        self.assertEqual(info['path'], self.temp_file.name)
        self.assertEqual(info['type'], 'list')
        self.assertEqual(info['total_ips'], 2)
        self.assertEqual(info['total_entries'], 2)
    
    def test_get_host_by_ip_dict_dataset(self):
        """Test host retrieval with dictionary-structured dataset"""
        dict_data = {
            "host1": {"ip": "192.168.1.100", "location": {"country": "US"}},
            "192.168.1.200": {"ip": "192.168.1.200", "location": {"country": "CA"}}
        }
        
        dict_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        json.dump(dict_data, dict_file)
        dict_file.close()
        
        try:
            dm = DataManager(dict_file.name)
            
            # Test finding by IP in value
            host1 = dm.get_host_by_ip("192.168.1.100")
            self.assertIsNotNone(host1)
            self.assertEqual(host1["ip"], "192.168.1.100")
            
            # Test finding by IP as key
            host2 = dm.get_host_by_ip("192.168.1.200")
            self.assertIsNotNone(host2)
            self.assertEqual(host2["ip"], "192.168.1.200")
        finally:
            os.unlink(dict_file.name)
    
    def test_empty_dataset(self):
        """Test handling of empty dataset"""
        empty_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        json.dump([], empty_file)
        empty_file.close()
        
        try:
            dm = DataManager(empty_file.name)
            ips = dm.get_all_ips()
            self.assertEqual(ips, [])
            
            host = dm.get_host_by_ip("192.168.1.1")
            self.assertIsNone(host)
        finally:
            os.unlink(empty_file.name)


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)