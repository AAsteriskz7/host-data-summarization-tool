import json
import os
from typing import Dict, List, Optional


class DataManager:
    """
    Handles JSON dataset loading and parsing for Censys host data.
    Provides methods for retrieving host data by IP address and listing all IPs.
    """
    
    def __init__(self, dataset_path: str = None):
        """
        Initialize DataManager with dataset path.
        
        Args:
            dataset_path: Path to the hosts_dataset.json file. 
                         Defaults to '../data/hosts_dataset.json'
        """
        if dataset_path is None:
            # Default path relative to backend directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.dataset_path = os.path.join(current_dir, '..', 'data', 'hosts_dataset.json')
        else:
            self.dataset_path = dataset_path
        
        self._dataset = None
        self._loaded = False
    
    def load_dataset(self) -> Dict:
        """
        Load and parse the JSON dataset file.
        
        Returns:
            Dict: The loaded dataset
            
        Raises:
            FileNotFoundError: If the dataset file doesn't exist
            json.JSONDecodeError: If the JSON file is malformed
            Exception: For other file reading errors
        """
        try:
            if not os.path.exists(self.dataset_path):
                raise FileNotFoundError(f"Dataset file not found: {self.dataset_path}")
            
            with open(self.dataset_path, 'r', encoding='utf-8') as file:
                self._dataset = json.load(file)
            
            # Validate that dataset is a dictionary or list
            if not isinstance(self._dataset, (dict, list)):
                raise ValueError("Dataset must be a JSON object or array")
            
            self._loaded = True
            return self._dataset
            
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(f"Malformed JSON in dataset file: {str(e)}", e.doc, e.pos)
        except FileNotFoundError:
            raise  # Re-raise FileNotFoundError as-is
        except ValueError:
            raise  # Re-raise ValueError as-is
        except Exception as e:
            raise Exception(f"Error loading dataset: {str(e)}")
    
    def get_host_by_ip(self, ip_address: str) -> Optional[Dict]:
        """
        Retrieve host data for a specific IP address.
        
        Args:
            ip_address: The IP address to look up
            
        Returns:
            Dict: Host data for the IP address, or None if not found
            
        Raises:
            Exception: If dataset hasn't been loaded
        """
        if not self._loaded:
            self.load_dataset()
        
        if not ip_address:
            return None
        
        # Handle different dataset structures
        if isinstance(self._dataset, dict):
            # If dataset is a dictionary, look for IP as key or in nested structure
            if ip_address in self._dataset:
                return self._dataset[ip_address]
            
            # Search through values if they contain IP information
            for key, value in self._dataset.items():
                if isinstance(value, dict) and value.get('ip') == ip_address:
                    return value
        
        elif isinstance(self._dataset, list):
            # If dataset is a list, search through items
            for item in self._dataset:
                if isinstance(item, dict) and item.get('ip') == ip_address:
                    return item
        
        return None
    
    def get_all_ips(self) -> List[str]:
        """
        Get a list of all IP addresses in the dataset.
        
        Returns:
            List[str]: List of all IP addresses found in the dataset
            
        Raises:
            Exception: If dataset hasn't been loaded
        """
        if not self._loaded:
            self.load_dataset()
        
        ips = []
        
        if isinstance(self._dataset, dict):
            # If dataset is a dictionary, collect IPs from keys and values
            for key, value in self._dataset.items():
                # Check if key is an IP address (simple validation)
                if self._is_valid_ip_format(key):
                    ips.append(key)
                
                # Check if value contains IP information
                if isinstance(value, dict) and 'ip' in value:
                    ip = value['ip']
                    if self._is_valid_ip_format(ip) and ip not in ips:
                        ips.append(ip)
        
        elif isinstance(self._dataset, list):
            # If dataset is a list, extract IPs from items
            for item in self._dataset:
                if isinstance(item, dict) and 'ip' in item:
                    ip = item['ip']
                    if self._is_valid_ip_format(ip) and ip not in ips:
                        ips.append(ip)
        
        return sorted(ips)
    
    def _is_valid_ip_format(self, ip: str) -> bool:
        """
        Basic validation to check if a string looks like an IP address.
        
        Args:
            ip: String to validate
            
        Returns:
            bool: True if string appears to be an IP address format
        """
        if not isinstance(ip, str):
            return False
        
        parts = ip.split('.')
        if len(parts) != 4:
            return False
        
        try:
            for part in parts:
                num = int(part)
                if not 0 <= num <= 255:
                    return False
            return True
        except ValueError:
            return False
    
    def is_loaded(self) -> bool:
        """
        Check if the dataset has been loaded.
        
        Returns:
            bool: True if dataset is loaded, False otherwise
        """
        return self._loaded
    
    def get_dataset_info(self) -> Dict:
        """
        Get information about the loaded dataset.
        
        Returns:
            Dict: Information about the dataset including size and structure
        """
        if not self._loaded:
            self.load_dataset()
        
        info = {
            'loaded': self._loaded,
            'path': self.dataset_path,
            'type': type(self._dataset).__name__,
            'total_ips': len(self.get_all_ips())
        }
        
        if isinstance(self._dataset, dict):
            info['total_entries'] = len(self._dataset)
        elif isinstance(self._dataset, list):
            info['total_entries'] = len(self._dataset)
        
        return info