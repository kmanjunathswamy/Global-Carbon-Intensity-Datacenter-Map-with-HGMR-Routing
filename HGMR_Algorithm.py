import pandas as pd
import numpy as np
from math import radians, cos, sin, sqrt, atan2
import pickle

class HGMRAlgorithm:
    def __init__(self, model_path, feature_columns_path, datacenters_path, countries_path):
        # Load Datacenters and Countries
        self.datacenters = pd.read_csv(datacenters_path)
        self.countries = pd.read_csv(countries_path)
        
        # Load XGBoost Model
        try:
            with open(model_path, 'rb') as f:
                self.model = pickle.load(f)
            with open(feature_columns_path, 'rb') as f:
                self.feature_columns = pickle.load(f)
        except:
            self.model = None
            self.feature_columns = None

    def calculate_distance(self, lat1, lon1, lat2, lon2):
        R = 6371  # Earth radius in km
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        return R * c

    def estimate_latency(self, distance_km):
        # Base fiber latency + distance overhead
        return 5.0 + (distance_km * 0.01)

    def get_carbon_prediction(self, country_name, hour, fallback_renewable):
        if self.model is None:
            return max(30, 500 - (fallback_renewable * 4)) # Fallback
            
        country_data = self.countries[self.countries['Country'].str.lower() == country_name.lower()]
        if country_data.empty:
            return max(30, 500 - (fallback_renewable * 4))
            
        row = country_data.iloc[0]
        feat_dict = {'Hour': hour}
        for col in self.feature_columns:
            if col != 'Hour':
                feat_dict[col] = row.get(col, 0)
                
        feat_df = pd.DataFrame([feat_dict])[self.feature_columns]
        pred = self.model.predict(feat_df)[0]
        return float(pred)

    def route_request(self, user_lat, user_lon, prompt_tokens, response_tokens, model_complexity, current_time, excluded_countries=None):
        if excluded_countries is None:
            excluded_countries = []
            
        utc_hour = current_time.hour
        total_tokens = prompt_tokens + response_tokens
        
        candidates = []
        
        for index, dc in self.datacenters.iterrows():
            country_name = dc['Country']
            
            # 🛑 SIMULATED DOWNTIME CHECK: Skip if country is excluded in UI
            if country_name in excluded_countries:
                continue

            country_data = self.countries[self.countries['Country'] == country_name]
            renewable_base = country_data.iloc[0]['Renewable_Percentage'] if not country_data.empty else 30
            
            # Network metrics
            distance = self.calculate_distance(user_lat, user_lon, dc['Latitude'], dc['Longitude'])
            latency = self.estimate_latency(distance)
            
            # Carbon & Time Metrics
            carbon_intensity = self.get_carbon_prediction(country_name, utc_hour, renewable_base)
            local_hour = (utc_hour + int(dc['Longitude'] / 15)) % 24
            
            # 1. Aggressive Solar Multiplier (DGSF)
            if 10 <= local_hour <= 15:
                dgsf = 2.5  # Massive boost for peak solar
                solar_factor = 1.0
            elif 7 <= local_hour <= 9 or 16 <= local_hour <= 18:
                dgsf = 1.2
                solar_factor = 0.5
            else:
                dgsf = 0.8  # Night penalty
                solar_factor = 0.0
                
            rss = renewable_base / 100.0
            green_efficiency = 100.0 / (carbon_intensity + 1.0)
            workload_pressure = np.log1p(total_tokens) / 10.0
            latency_penalty = np.log1p(latency)
            
            # 2. Base CPI Calculation
            cpi_base = (carbon_intensity * workload_pressure) / (rss + solar_factor + 0.1)
            
            # 3. EXPONENTIAL CARBON PENALTY (The Oslo Fix)
            if carbon_intensity > 200:
                # If carbon is 400, this multiplies CPI by (400/100)^2 = 16x penalty!
                exponential_penalty = (carbon_intensity / 100.0) ** 2
                cpi = cpi_base * exponential_penalty
            else:
                cpi = cpi_base
                
            # Final HGMR Score
            numerator = rss * dgsf * green_efficiency * workload_pressure
            denominator = latency_penalty + cpi
            hgmr_score = numerator / denominator if denominator > 0 else 0
            
            candidates.append({
                'datacenter': dc.to_dict(),
                'hgmr_score': hgmr_score,
                'carbon_intensity': round(carbon_intensity, 2),
                'renewable_percentage': renewable_base,
                'distance_km': round(distance, 2),
                'latency_ms': round(latency, 2),
                'algorithm_metrics': {
                    'RSS (Renewable Stability)': rss,
                    'DGSF (Dynamic Green Shift)': dgsf,
                    'Green Efficiency': green_efficiency,
                    'Workload Pressure': workload_pressure,
                    'Latency Penalty': latency_penalty,
                    'CPI (Carbon Pressure Index)': cpi
                }
            })
            
        if not candidates:
            raise ValueError("No datacenters available. Check if all countries are excluded.")
            
        # Sort candidates by highest HGMR score
        sorted_candidates = sorted(candidates, key=lambda x: x['hgmr_score'], reverse=True)
        
        # 4. GEOGRAPHIC DIVERSITY FILTER
        best_dc = sorted_candidates[0]
        final_alternatives = []
        seen_countries = {best_dc['datacenter']['Country']}
        
        for alt in sorted_candidates[1:]:
            alt_country = alt['datacenter']['Country']
            if alt_country not in seen_countries:
                final_alternatives.append({
                    'datacenter': alt['datacenter'],
                    'hgmr_score': alt['hgmr_score'],
                    'carbon_intensity': alt['carbon_intensity'],
                    'network_latency': alt['latency_ms']
                })
                seen_countries.add(alt_country)
            
            if len(final_alternatives) >= 3:
                break
                
        return {
            'selected_datacenter': best_dc['datacenter'],
            'hgmr_score': best_dc['hgmr_score'],
            'carbon_intensity': best_dc['carbon_intensity'],
            'renewable_percentage': best_dc['renewable_percentage'],
            'distance_km': best_dc['distance_km'],
            'latency_ms': best_dc['latency_ms'],
            'workload_tokens': total_tokens,
            'algorithm_metrics': best_dc['algorithm_metrics'],
            'alternatives': final_alternatives
        }

    def compare_with_traditional(self, user_lat, user_lon, workload_tokens, current_time):
        # Simple nearest-distance routing
        trad_candidates = []
        for index, dc in self.datacenters.iterrows():
            dist = self.calculate_distance(user_lat, user_lon, dc['Latitude'], dc['Longitude'])
            trad_candidates.append({'dc': dc, 'dist': dist})
            
        trad_best = min(trad_candidates, key=lambda x: x['dist'])['dc']
        trad_latency = self.estimate_latency(min(trad_candidates, key=lambda x: x['dist'])['dist'])
        
        country_data = self.countries[self.countries['Country'] == trad_best['Country']]
        trad_renewable = country_data.iloc[0]['Renewable_Percentage'] if not country_data.empty else 30
        trad_carbon = self.get_carbon_prediction(trad_best['Country'], current_time.hour, trad_renewable)
        
        # HGMR routing
        hgmr_result = self.route_request(user_lat, user_lon, workload_tokens/2, workload_tokens/2, "normal", current_time)
        
        carbon_saved = trad_carbon - hgmr_result['carbon_intensity']
        pct_improvement = (carbon_saved / trad_carbon * 100) if trad_carbon > 0 else 0
        
        return {
            'traditional': {
                'datacenter': trad_best.to_dict(),
                'distance_km': round(min(trad_candidates, key=lambda x: x['dist'])['dist'], 2),
                'latency_ms': round(trad_latency, 2),
                'carbon_intensity': round(trad_carbon, 2)
            },
            'hgmr': hgmr_result,
            'carbon_saved_gco2': carbon_saved,
            'percent_improvement': max(0, pct_improvement),
            'num_candidates': len(self.datacenters)
        }