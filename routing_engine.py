# routing_engine.py
"""
Routing Engine for HGMR Algorithm
Integrates with trained XGBoost model and provides routing decisions
"""

import pandas as pd
import numpy as np
from datetime import datetime
import pytz
from math import radians, cos, sin, sqrt, atan2
from typing import Dict, List, Tuple, Optional
import os

# Import HGMR Algorithm
from HGMR_Algorithm import HGMRAlgorithm


class RoutingEngine:
    """
    Main Routing Engine that uses HGMR Algorithm
    Provides routing decisions for LLM requests
    """
    
    def __init__(self, datacenters_df=None, countries_df=None):
        """
        Initialize routing engine with HGMR algorithm
        """
        # Initialize HGMR Algorithm (it loads your trained model)
        self.hgmr = HGMRAlgorithm()
        
        # Store dataframes if provided
        self.datacenters_df = datacenters_df if datacenters_df is not None else self.hgmr.datacenters
        self.countries_df = countries_df
        
        print(f"✅ Routing Engine initialized with HGMR Algorithm")
        print(f"   Model loaded: {self.hgmr.model_loaded}")
        print(f"   Datacenters: {len(self.datacenters_df)}")
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points in km"""
        R = 6371
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        return R * c
    
    def estimate_latency(self, distance_km: float) -> float:
        """Estimate network latency in milliseconds"""
        return (distance_km / 100) + 50
    
    def get_carbon_intensity(self, country: str, hour: int, day: int = 0, month: int = 6) -> float:
        """
        Get carbon intensity using trained model via HGMR
        """
        return self.hgmr._get_carbon_prediction(country, hour, day, month)
    
    def get_renewable_percentage(self, country: str) -> float:
        """Get renewable percentage for a country"""
        return self.hgmr.country_renewable.get(country, 30)
    
    # =============================================================
    # ROUTING METHODS
    # =============================================================
    
    def route_traditional(self, user_lat: float, user_lon: float) -> Dict:
        """
        Traditional routing: nearest datacenter by distance
        """
        best_dc = None
        best_distance = float('inf')
        
        for _, dc in self.datacenters_df.iterrows():
            distance = self.calculate_distance(user_lat, user_lon, 
                                               dc['Latitude'], dc['Longitude'])
            if distance < best_distance:
                best_distance = distance
                best_dc = dc
        
        latency = self.estimate_latency(best_distance)
        carbon = self.get_carbon_intensity(best_dc['Country'], datetime.now().hour)
        
        return {
            'datacenter': best_dc,
            'distance_km': round(best_distance, 2),
            'latency_ms': round(latency, 2),
            'carbon_intensity': round(carbon, 2),
            'method': 'Traditional (Nearest)'
        }
    
    def route_hgmr(self, user_lat: float, user_lon: float, 
                   prompt_tokens: int = 500, response_tokens: int = 750,
                   model_complexity: str = "normal",
                   current_time: datetime = None) -> Dict:
        """
        HGMR routing: uses Hybrid Green Multi-Objective Algorithm
        """
        result = self.hgmr.route_request(
            user_lat=user_lat,
            user_lon=user_lon,
            prompt_tokens=prompt_tokens,
            response_tokens=response_tokens,
            model_complexity=model_complexity,
            current_time=current_time
        )
        
        return {
            'datacenter': result['selected_datacenter'],
            'hgmr_score': result['hgmr_score'],
            'distance_km': result['distance_km'],
            'latency_ms': result['latency_ms'],
            'carbon_intensity': result['carbon_intensity'],
            'renewable_percentage': result['renewable_percentage'],
            'algorithm_metrics': result['algorithm_metrics'],
            'method': 'HGMR (Hybrid Green Multi-Objective Routing)'
        }
    
    def compare_routing(self, user_lat: float, user_lon: float,
                        prompt_tokens: int = 500, response_tokens: int = 750,
                        model_complexity: str = "normal") -> Dict:
        """
        Compare Traditional vs HGMR routing
        """
        traditional = self.route_traditional(user_lat, user_lon)
        hgmr = self.route_hgmr(user_lat, user_lon, prompt_tokens, response_tokens, model_complexity)
        
        carbon_saved = traditional['carbon_intensity'] - hgmr['carbon_intensity']
        percent_improvement = (carbon_saved / traditional['carbon_intensity']) * 100 if traditional['carbon_intensity'] > 0 else 0
        latency_increase = hgmr['latency_ms'] - traditional['latency_ms']
        
        return {
            'traditional': traditional,
            'hgmr': hgmr,
            'carbon_saved_gco2': round(carbon_saved, 2),
            'percent_improvement': round(percent_improvement, 2),
            'latency_tradeoff_ms': round(latency_increase, 2),
            'is_green_better': carbon_saved > 0
        }
    
    def get_all_datacenters_scores(self, user_lat: float, user_lon: float,
                                    workload_tokens: int = 1250,
                                    model_complexity: str = "normal") -> List[Dict]:
        """
        Get HGMR scores for all datacenters (for visualization)
        """
        results = []
        current_time = datetime.now(pytz.UTC)
        
        for _, dc in self.datacenters_df.iterrows():
            score = self.hgmr.calculate_hgmr_score(
                dc, user_lat, user_lon,
                current_time.hour, current_time.weekday(), current_time.month,
                workload_tokens, model_complexity
            )
            results.append(score)
        
        # Sort by HGMR score
        results.sort(key=lambda x: x['hgmr_score'], reverse=True)
        return results
    
    def get_routing_recommendation(self, user_lat: float, user_lon: float,
                                    prompt_text: str = "",
                                    model: str = "GPT-4",
                                    complexity: str = "normal") -> Dict:
        """
        Complete routing recommendation with explanation
        """
        # Token estimation
        prompt_tokens = len(prompt_text.split()) * 1.33 if prompt_text else 500
        response_tokens = int(prompt_tokens * 1.5)
        total_tokens = int(prompt_tokens + response_tokens)
        
        # Get HGMR routing
        hgmr_result = self.route_hgmr(user_lat, user_lon, 
                                       int(prompt_tokens), response_tokens, 
                                       complexity)
        
        # Get traditional for comparison
        traditional = self.route_traditional(user_lat, user_lon)
        
        # Calculate benefits
        carbon_saved = traditional['carbon_intensity'] - hgmr_result['carbon_intensity']
        
        # Generate explanation
        explanation = self._generate_explanation(hgmr_result, traditional, carbon_saved)
        
        return {
            'routing_decision': hgmr_result,
            'traditional_alternative': traditional,
            'carbon_saved_gco2': round(carbon_saved, 2),
            'total_tokens': total_tokens,
            'explanation': explanation,
            'algorithm_used': 'HGMR (Hybrid Green Multi-Objective Routing)'
        }
    
    def _generate_explanation(self, hgmr: Dict, traditional: Dict, carbon_saved: float) -> str:
        """Generate human-readable explanation of routing decision"""
        
        dc = hgmr['datacenter']
        metrics = hgmr['algorithm_metrics']
        
        explanation = f"""
        🎯 **HGMR Algorithm Decision**
        
        Selected: **{dc['City']}, {dc['Country']}** ({dc['Provider']})
        
        **Why this datacenter?**
        - Carbon Intensity: {hgmr['carbon_intensity']} gCO₂/kWh ({carbon_saved:.0f} gCO₂/kWh cleaner than traditional)
        - Renewable Energy: {hgmr['renewable_percentage']}%
        - Network Latency: {hgmr['latency_ms']} ms
        - HGMR Score: {hgmr['hgmr_score']:.4f}
        
        **Algorithm Metrics:**
        - CPI (Carbon Pressure): {metrics['CPI (Carbon Pressure Index)']}
        - DGSF (Dynamic Green Shift): {metrics['DGSF (Dynamic Green Shift)']}
        - RSS (Renewable Stability): {metrics['RSS (Renewable Stability)']}
        
        **Comparison with Traditional Routing:**
        - Traditional would send to: {traditional['datacenter']['City']}, {traditional['datacenter']['Country']}
        - Traditional carbon: {traditional['carbon_intensity']} gCO₂/kWh
        - Your carbon saving: {carbon_saved:.0f} gCO₂/kWh
        
        🌱 **Environmental Impact:** This routing decision saves approximately {carbon_saved * 10:.0f} g CO₂ per 1000 tokens.
        """
        
        return explanation


# =============================================================
# VISUALIZATION DATA PREPARATION
# =============================================================

def prepare_routing_visualization_data(routing_result: Dict, user_location: Tuple) -> Dict:
    """
    Prepare data for map visualization
    """
    selected_dc = routing_result['routing_decision']['datacenter']
    traditional_dc = routing_result['traditional_alternative']['datacenter']
    
    return {
        'user': {
            'lat': user_location[0],
            'lon': user_location[1],
            'name': 'User Location'
        },
        'selected': {
            'lat': selected_dc['Latitude'],
            'lon': selected_dc['Longitude'],
            'name': f"{selected_dc['City']}, {selected_dc['Country']}",
            'carbon': routing_result['routing_decision']['carbon_intensity'],
            'latency': routing_result['routing_decision']['latency_ms'],
            'renewable': routing_result['routing_decision']['renewable_percentage'],
            'score': routing_result['routing_decision']['hgmr_score']
        },
        'traditional': {
            'lat': traditional_dc['Latitude'],
            'lon': traditional_dc['Longitude'],
            'name': f"{traditional_dc['City']}, {traditional_dc['Country']}",
            'carbon': routing_result['traditional_alternative']['carbon_intensity'],
            'latency': routing_result['traditional_alternative']['latency_ms']
        },
        'carbon_saved': routing_result['carbon_saved_gco2'],
        'algorithm_metrics': routing_result['routing_decision']['algorithm_metrics']
    }


# Test the module
if __name__ == "__main__":
    print("=" * 60)
    print("Testing Routing Engine with HGMR Algorithm")
    print("=" * 60)
    
    engine = RoutingEngine()
    
    # Test routing from Bengaluru
    result = engine.get_routing_recommendation(
        user_lat=12.9716,
        user_lon=77.5946,
        prompt_text="Explain quantum computing in simple terms",
        model="GPT-4",
        complexity="normal"
    )
    
    print(result['explanation'])