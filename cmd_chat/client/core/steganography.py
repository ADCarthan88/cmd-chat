import base64
import random
import string
import json
from typing import List

class TrafficSteganography:
    """Hide chat messages in innocent-looking traffic"""
    
    def __init__(self):
        self.cover_templates = [
            # Fake HTTP requests
            "GET /api/weather?city={city}&temp={temp} HTTP/1.1",
            "POST /api/news/article/{id} HTTP/1.1",
            "GET /images/photo_{id}.jpg HTTP/1.1",
            # Fake API calls
            '{"action": "get_stock", "symbol": "{symbol}", "price": {price}}',
            '{"type": "log", "level": "info", "message": "{message}"}',
        ]
        
    def hide_message(self, message: str) -> str:
        """Hide message in innocent traffic"""
        encoded = base64.b64encode(message.encode()).decode()
        
        # Choose random template
        template = random.choice(self.cover_templates)
        
        # Generate fake data
        fake_data = self._generate_fake_data()
        
        # Hide encoded message in fake data
        if "city" in template:
            fake_data["city"] = self._embed_in_string(encoded, fake_data["city"])
        elif "message" in template:
            fake_data["message"] = self._embed_in_string(encoded, fake_data["message"])
        
        return template.format(**fake_data)
    
    def extract_message(self, traffic: str) -> str:
        """Extract hidden message from traffic"""
        try:
            # Find embedded data
            for template in self.cover_templates:
                if any(key in traffic for key in ["{city}", "{message}", "{symbol}"]):
                    # Extract embedded string
                    embedded = self._extract_from_traffic(traffic)
                    if embedded:
                        return base64.b64decode(embedded).decode()
        except:
            pass
        return ""
    
    def _generate_fake_data(self) -> dict:
        """Generate realistic fake data"""
        cities = ["London", "Paris", "Tokyo", "NewYork", "Berlin"]
        symbols = ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN"]
        
        return {
            "city": random.choice(cities),
            "temp": random.randint(15, 35),
            "id": random.randint(1000, 9999),
            "symbol": random.choice(symbols),
            "price": round(random.uniform(100, 500), 2),
            "message": self._generate_fake_log()
        }
    
    def _generate_fake_log(self) -> str:
        """Generate fake log message"""
        actions = ["User login", "File accessed", "Cache updated", "Request processed"]
        return f"{random.choice(actions)} at {random.randint(1000, 9999)}"
    
    def _embed_in_string(self, data: str, cover: str) -> str:
        """Embed data in cover string using LSB"""
        # Simplified embedding - mix data into cover string
        result = ""
        data_idx = 0
        
        for i, char in enumerate(cover):
            result += char
            if data_idx < len(data) and i % 3 == 0:
                # Insert data character every 3rd position
                result += data[data_idx]
                data_idx += 1
        
        return result
    
    def _extract_from_traffic(self, traffic: str) -> str:
        """Extract embedded data from traffic"""
        # Simplified extraction
        extracted = ""
        for i, char in enumerate(traffic):
            if i % 4 == 0 and char.isalnum():
                extracted += char
        return extracted[:50]  # Limit extraction

class DecoyTraffic:
    """Generate realistic decoy traffic"""
    
    def __init__(self):
        self.patterns = [
            self._web_browsing,
            self._api_calls,
            self._file_downloads,
            self._social_media
        ]
    
    async def generate_decoy(self):
        """Generate random decoy traffic"""
        pattern = random.choice(self.patterns)
        return await pattern()
    
    async def _web_browsing(self):
        """Simulate web browsing"""
        sites = ["news.com", "weather.org", "shopping.net"]
        return f"GET https://{random.choice(sites)}/page_{random.randint(1,100)}"
    
    async def _api_calls(self):
        """Simulate API calls"""
        return f'{{"api": "data", "timestamp": {int(time.time())}}}'
    
    async def _file_downloads(self):
        """Simulate file downloads"""
        return f"GET /files/document_{random.randint(1,1000)}.pdf"
    
    async def _social_media(self):
        """Simulate social media activity"""
        return f'{{"action": "like", "post_id": {random.randint(1,10000)}}}'