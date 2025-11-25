import requests
import json
import logging
import os
from typing import Dict, Optional
from config import APIConfig

class QuoteFetcher:
    def __init__(self):
        self.config = APIConfig()
        self.logger = logging.getLogger(__name__)
        self.session = requests.Session()
    
    def fetch_from_api_ninjas(self) -> Optional[Dict]:
        """Fetch quote from API Ninjas"""
        try:
            api_key = os.getenv('API_NINJAS_KEY')
            if not api_key:
                return None
                
            headers = {'X-Api-Key': api_key}
            response = self.session.get(
                self.config.QUOTE_APIS['api_ninjas']['url'],
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data and isinstance(data, list) and len(data) > 0:
                    return {
                        'text': data[0]['quote'],
                        'author': data[0].get('author', 'Unknown'),
                        'source': 'api_ninjas'
                    }
        except Exception as e:
            self.logger.debug(f"API Ninjas failed: {e}")
        return None
    
    def fetch_from_zenquotes(self) -> Optional[Dict]:
        """Fetch quote from ZenQuotes"""
        try:
            response = self.session.get(
                self.config.QUOTE_APIS['zenquotes']['url'],
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data and isinstance(data, list) and len(data) > 0:
                    return {
                        'text': data[0]['q'],
                        'author': data[0].get('a', 'Unknown'),
                        'source': 'zenquotes'
                    }
        except Exception as e:
            self.logger.debug(f"ZenQuotes failed: {e}")
        return None
    
    def fetch_from_quotable(self) -> Optional[Dict]:
        """Fetch quote from Quotable"""
        try:
            response = self.session.get(
                self.config.QUOTE_APIS['quotable']['url'],
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'text': data['content'],
                    'author': data.get('author', 'Unknown'),
                    'source': 'quotable'
                }
        except Exception as e:
            self.logger.debug(f"Quotable failed: {e}")
        return None
    
    def fetch_from_quotes_rest(self) -> Optional[Dict]:
        """Fetch quote from Quotes REST"""
        try:
            response = self.session.get(
                self.config.QUOTE_APIS['quotes_rest']['url'],
                params={'language': 'en'},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'contents' in data and 'quotes' in data['contents']:
                    quote_data = data['contents']['quotes'][0]
                    return {
                        'text': quote_data['quote'],
                        'author': quote_data.get('author', 'Unknown'),
                        'source': 'quotes_rest'
                    }
        except Exception as e:
            self.logger.debug(f"Quotes REST failed: {e}")
        return None
    
    def fetch_from_motivational_spark(self) -> Optional[Dict]:
        """Fetch quote from Motivational Spark"""
        try:
            response = self.session.get(
                self.config.QUOTE_APIS['motivational_spark']['url'],
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    return {
                        'text': data[0]['quote'],
                        'author': data[0].get('author', 'Unknown'),
                        'source': 'motivational_spark'
                    }
        except Exception as e:
            self.logger.debug(f"Motivational Spark failed: {e}")
        return None
    
    def fetch_quote(self) -> Optional[Dict]:
        """Try all quote APIs in order until one succeeds"""
        api_methods = [
            self.fetch_from_api_ninjas,
            self.fetch_from_zenquotes, 
            self.fetch_from_quotable,
            self.fetch_from_quotes_rest,
            self.fetch_from_motivational_spark
        ]
        
        for method in api_methods:
            result = method()
            if result:
                self.logger.info(f"Successfully fetched quote from {result['source']}")
                return result
        
        self.logger.warning("All quote APIs failed")
        return None