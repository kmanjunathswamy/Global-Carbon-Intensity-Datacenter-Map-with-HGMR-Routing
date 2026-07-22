import pandas as pd
import random

def generate_1000_datacenters():
    """Generate 1000+ datacenters and save to CSV"""
    
    all_dcs = []
    
    # US Datacenters (350)
    us_cities = [
        ("Ashburn", "VA", 39.0438, -77.4874, 70),
        ("Reston", "VA", 38.9586, -77.3570, 40),
        ("Seattle", "WA", 47.6062, -122.3321, 50),
        ("San Francisco", "CA", 37.7749, -122.4194, 35),
        ("San Jose", "CA", 37.3382, -121.8863, 50),
        ("Los Angeles", "CA", 34.0522, -118.2437, 45),
        ("Phoenix", "AZ", 33.4484, -112.0740, 40),
        ("Denver", "CO", 39.7392, -104.9903, 35),
        ("Dallas", "TX", 32.7767, -96.7970, 55),
        ("Chicago", "IL", 41.8781, -87.6298, 50),
        ("Atlanta", "GA", 33.7490, -84.3880, 40),
        ("Miami", "FL", 25.7617, -80.1918, 35),
        ("New York", "NY", 40.7128, -74.0060, 55),
        ("Boston", "MA", 42.3601, -71.0589, 35),
        ("Portland", "OR", 45.5152, -122.6784, 30),
        ("Salt Lake City", "UT", 40.7608, -111.8910, 30),
        ("Austin", "TX", 30.2672, -97.7431, 35),
        ("Houston", "TX", 29.7604, -95.3698, 35),
        ("Detroit", "MI", 42.3314, -83.0458, 25),
    ]
    
    for city, state, lat, lon, count in us_cities:
        for j in range(count):
            provider = ["HyperScale", "AWS", "Azure", "Google"][j % 4]
            lat_jitter = random.uniform(-0.05, 0.05)
            lon_jitter = random.uniform(-0.05, 0.05)
            all_dcs.append({
                'Datacenter': f"US-{city[:3].upper()}-{j:03d}",
                'Country': 'United States',
                'City': f"{city}, {state}",
                'Provider': provider,
                'Latitude': lat + lat_jitter,
                'Longitude': lon + lon_jitter
            })
    
    # China Datacenters (150)
    china_cities = [
        ("Beijing", 39.9042, 116.4074, 45),
        ("Shanghai", 31.2304, 121.4737, 50),
        ("Shenzhen", 22.5431, 114.0579, 40),
        ("Guangzhou", 23.1291, 113.2644, 35),
        ("Hangzhou", 30.2741, 120.1551, 25),
        ("Chengdu", 30.5728, 104.0668, 20),
        ("Wuhan", 30.5928, 114.3055, 20),
        ("Nanjing", 32.0603, 118.7969, 15),
        ("Tianjin", 39.0841, 117.2009, 15),
    ]
    
    for city, lat, lon, count in china_cities:
        for j in range(count):
            provider = ["HyperScale", "AWS", "Azure", "Google", "Tencent"][j % 5]
            lat_jitter = random.uniform(-0.08, 0.08)
            lon_jitter = random.uniform(-0.08, 0.08)
            all_dcs.append({
                'Datacenter': f"CN-{city[:3].upper()}-{j:03d}",
                'Country': 'China',
                'City': city,
                'Provider': provider,
                'Latitude': lat + lat_jitter,
                'Longitude': lon + lon_jitter
            })
    
    # India Datacenters (100)
    india_cities = [
        ("Mumbai", 19.0760, 72.8777, 35),
        ("Delhi", 28.6139, 77.2090, 25),
        ("Bangalore", 12.9716, 77.5946, 30),
        ("Hyderabad", 17.3850, 78.4867, 20),
        ("Chennai", 13.0827, 80.2707, 15),
        ("Pune", 18.5204, 73.8567, 15),
        ("Kolkata", 22.5726, 88.3639, 10),
        ("Ahmedabad", 23.0225, 72.5714, 10),
    ]
    
    for city, lat, lon, count in india_cities:
        for j in range(count):
            provider = ["HyperScale", "AWS", "Azure", "Google"][j % 4]
            lat_jitter = random.uniform(-0.06, 0.06)
            lon_jitter = random.uniform(-0.06, 0.06)
            all_dcs.append({
                'Datacenter': f"IN-{city[:3].upper()}-{j:03d}",
                'Country': 'India',
                'City': city,
                'Provider': provider,
                'Latitude': lat + lat_jitter,
                'Longitude': lon + lon_jitter
            })
    
    # Europe Datacenters (250)
    europe_cities = [
        ("London", "United Kingdom", 51.5074, -0.1278, 55),
        ("Frankfurt", "Germany", 50.1109, 8.6821, 50),
        ("Amsterdam", "Netherlands", 52.3792, 4.8994, 45),
        ("Paris", "France", 48.8566, 2.3522, 40),
        ("Dublin", "Ireland", 53.3498, -6.2603, 35),
        ("Stockholm", "Sweden", 59.3293, 18.0686, 30),
        ("Madrid", "Spain", 40.4168, -3.7038, 30),
        ("Milan", "Italy", 45.4642, 9.1900, 25),
        ("Berlin", "Germany", 52.5200, 13.4050, 30),
        ("Zurich", "Switzerland", 47.3769, 8.5417, 25),
        ("Vienna", "Austria", 48.2082, 16.3738, 20),
        ("Warsaw", "Poland", 52.2297, 21.0122, 25),
        ("Prague", "Czech Republic", 50.0755, 14.4378, 20),
        ("Brussels", "Belgium", 50.8503, 4.3517, 25),
        ("Oslo", "Norway", 59.9139, 10.7522, 20),
        ("Copenhagen", "Denmark", 55.6761, 12.5683, 20),
        ("Helsinki", "Finland", 60.1699, 24.9384, 15),
        ("Lisbon", "Portugal", 38.7223, -9.1393, 15),
        ("Moscow", "Russia", 55.7558, 37.6173, 30),
    ]
    
    for city, country, lat, lon, count in europe_cities:
        for j in range(count):
            provider = ["HyperScale", "AWS", "Azure", "Google"][j % 4]
            lat_jitter = random.uniform(-0.05, 0.05)
            lon_jitter = random.uniform(-0.05, 0.05)
            all_dcs.append({
                'Datacenter': f"EU-{city[:3].upper()}-{j:03d}",
                'Country': country,
                'City': city,
                'Provider': provider,
                'Latitude': lat + lat_jitter,
                'Longitude': lon + lon_jitter
            })
    
    # Asia Pacific Datacenters (150)
    apac_cities = [
        ("Tokyo", "Japan", 35.6762, 139.6503, 45),
        ("Seoul", "South Korea", 37.5665, 126.9780, 40),
        ("Singapore", "Singapore", 1.3521, 103.8198, 45),
        ("Sydney", "Australia", -33.8688, 151.2093, 35),
        ("Melbourne", "Australia", -37.8136, 144.9631, 25),
        ("Osaka", "Japan", 34.6937, 135.5023, 20),
        ("Hong Kong", "China", 22.3193, 114.1694, 30),
        ("Taipei", "Taiwan", 25.0330, 121.5654, 20),
        ("Kuala Lumpur", "Malaysia", 3.1390, 101.6869, 15),
        ("Bangkok", "Thailand", 13.7367, 100.5231, 15),
        ("Jakarta", "Indonesia", -6.2088, 106.8456, 20),
        ("Manila", "Philippines", 14.5995, 120.9842, 15),
        ("Auckland", "New Zealand", -36.8485, 174.7633, 15),
    ]
    
    for city, country, lat, lon, count in apac_cities:
        for j in range(count):
            provider = ["HyperScale", "AWS", "Azure", "Google"][j % 4]
            lat_jitter = random.uniform(-0.07, 0.07)
            lon_jitter = random.uniform(-0.07, 0.07)
            all_dcs.append({
                'Datacenter': f"AP-{city[:3].upper()}-{j:03d}",
                'Country': country,
                'City': city,
                'Provider': provider,
                'Latitude': lat + lat_jitter,
                'Longitude': lon + lon_jitter
            })
    
    # South America Datacenters (60)
    sa_cities = [
        ("Sao Paulo", "Brazil", -23.5505, -46.6333, 30),
        ("Rio de Janeiro", "Brazil", -22.9068, -43.1729, 15),
        ("Santiago", "Chile", -33.4489, -70.6693, 15),
        ("Buenos Aires", "Argentina", -34.6037, -58.3816, 10),
        ("Bogota", "Colombia", 4.7110, -74.0721, 10),
        ("Lima", "Peru", -12.0464, -77.0428, 10),
    ]
    
    for city, country, lat, lon, count in sa_cities:
        for j in range(count):
            provider = ["HyperScale", "AWS", "Azure", "Google"][j % 4]
            lat_jitter = random.uniform(-0.08, 0.08)
            lon_jitter = random.uniform(-0.08, 0.08)
            all_dcs.append({
                'Datacenter': f"SA-{city[:3].upper()}-{j:03d}",
                'Country': country,
                'City': city,
                'Provider': provider,
                'Latitude': lat + lat_jitter,
                'Longitude': lon + lon_jitter
            })
    
    # Middle East & Africa Datacenters (50)
    mea_cities = [
        ("Dubai", "United Arab Emirates", 25.2048, 55.2708, 20),
        ("Tel Aviv", "Israel", 32.0853, 34.7818, 15),
        ("Johannesburg", "South Africa", -26.2041, 28.0473, 20),
        ("Nairobi", "Kenya", -1.2921, 36.8219, 10),
        ("Cairo", "Egypt", 30.0444, 31.2357, 10),
        ("Lagos", "Nigeria", 6.5244, 3.3792, 8),
        ("Casablanca", "Morocco", 33.5731, -7.5898, 8),
        ("Riyadh", "Saudi Arabia", 24.7136, 46.6753, 10),
    ]
    
    for city, country, lat, lon, count in mea_cities:
        for j in range(count):
            provider = ["HyperScale", "AWS", "Azure"][j % 3]
            lat_jitter = random.uniform(-0.1, 0.1)
            lon_jitter = random.uniform(-0.1, 0.1)
            all_dcs.append({
                'Datacenter': f"MEA-{city[:3].upper()}-{j:03d}",
                'Country': country,
                'City': city,
                'Provider': provider,
                'Latitude': lat + lat_jitter,
                'Longitude': lon + lon_jitter
            })
    
    # Canada Datacenters (40)
    canada_cities = [
        ("Toronto", "Canada", 43.6532, -79.3832, 20),
        ("Vancouver", "Canada", 49.2827, -123.1207, 15),
        ("Montreal", "Canada", 45.5017, -73.5673, 15),
        ("Ottawa", "Canada", 45.4215, -75.6972, 10),
    ]
    
    for city, country, lat, lon, count in canada_cities:
        for j in range(count):
            provider = ["HyperScale", "AWS", "Azure"][j % 3]
            lat_jitter = random.uniform(-0.05, 0.05)
            lon_jitter = random.uniform(-0.05, 0.05)
            all_dcs.append({
                'Datacenter': f"CA-{city[:3].upper()}-{j:03d}",
                'Country': 'Canada',
                'City': city,
                'Provider': provider,
                'Latitude': lat + lat_jitter,
                'Longitude': lon + lon_jitter
            })
    
    df = pd.DataFrame(all_dcs)
    df.to_csv('datacenters.csv', index=False)
    print(f"✅ Generated {len(df):,} datacenters and saved to datacenters.csv")
    print(f"📊 Breakdown by provider:")
    print(df['Provider'].value_counts())
    return df

if __name__ == "__main__":
    generate_1000_datacenters()