# -*- coding: utf-8 -*-
"""
UPDATE MAPS WITH HELIPADS AND AIRPORTS
======================================
Adds helipad markers (by category) and other airport markers to the existing maps.
Central airport is shown in a distinctive gold color.
"""

import pandas as pd
import re
import os
import math

# City configurations (same as main analysis)
CITIES = {
    'los_angeles': {
        'name': 'Los Angeles', 'state': 'CA',
        'center_lat': 34.0522, 'center_lon': -118.2437,
        'airport_code': 'LAX', 'airport_lat': 33.9416, 'airport_lon': -118.4085,
        'radius_km': 100,
    },
    'new_york': {
        'name': 'New York', 'state': 'NY',
        'center_lat': 40.7128, 'center_lon': -74.0060,
        'airport_code': 'JFK', 'airport_lat': 40.6413, 'airport_lon': -73.7781,
        'radius_km': 180,
    },
    'chicago': {
        'name': 'Chicago', 'state': 'IL',
        'center_lat': 41.8781, 'center_lon': -87.6298,
        'airport_code': 'ORD', 'airport_lat': 41.9742, 'airport_lon': -87.9073,
        'radius_km': 100,
    },
    'dallas': {
        'name': 'Dallas', 'state': 'TX',
        'center_lat': 32.7767, 'center_lon': -96.7970,
        'airport_code': 'DFW', 'airport_lat': 32.8998, 'airport_lon': -97.0403,
        'radius_km': 100,
    },
    'houston': {
        'name': 'Houston', 'state': 'TX',
        'center_lat': 29.7604, 'center_lon': -95.3698,
        'airport_code': 'IAH', 'airport_lat': 29.9902, 'airport_lon': -95.3368,
        'radius_km': 100,
    },
    'miami': {
        'name': 'Miami', 'state': 'FL',
        'center_lat': 25.7617, 'center_lon': -80.1918,
        'airport_code': 'MIA', 'airport_lat': 25.7959, 'airport_lon': -80.2870,
        'radius_km': 100,
    },
    'san_francisco': {
        'name': 'San Francisco', 'state': 'CA',
        'center_lat': 37.7749, 'center_lon': -122.4194,
        'airport_code': 'SFO', 'airport_lat': 37.6213, 'airport_lon': -122.3790,
        'radius_km': 100,
    }
}

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in km between two points"""
    if pd.isna(lat1) or pd.isna(lon1) or pd.isna(lat2) or pd.isna(lon2):
        return float('inf')
    R = 6371
    dLat = math.radians(lat2 - lat1)
    dLon = math.radians(lon2 - lon1)
    a = math.sin(dLat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dLon/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

def categorize_heliport(name):
    """Categorize heliport based on name patterns"""
    name_lower = name.lower() if pd.notna(name) else ''
    
    # Hospital patterns
    hospital_keywords = ['hospital', 'medical center', 'medical ctr', 'healthcare', 'health center', 
                         'med center', 'med ctr', 'clinic', 'health system', 'regional health',
                         'emergency', 'trauma', 'children', 'memorial hospital', 'mercy', 
                         'providence', 'kaiser', 'adventist', 'baptist', 'methodist', 'presbyterian',
                         'st. mary', 'st mary', 'saint mary']
    for kw in hospital_keywords:
        if kw in name_lower:
            return 'hospital'
    
    # Military patterns
    military_keywords = ['army', 'navy', 'marine', 'air force', 'usmc', 'military', 'fort ', 'ft ',
                         'camp ', 'naf ', 'nas ', 'mcas', 'afb', 'national guard', 'coast guard',
                         'uscg', 'jba ', 'pentagon', 'mil ']
    for kw in military_keywords:
        if kw in name_lower:
            return 'military'
    
    return 'private'

def load_airport_data():
    """Load and process airport/helipad data"""
    print("Loading airport data...")
    df = pd.read_csv('airports_data.csv')
    
    # Filter to US only
    df_us = df[df['iso_country'] == 'US'].copy()
    
    # Separate heliports and airports
    heliports = df_us[df_us['type'] == 'heliport'].copy()
    airports = df_us[df_us['type'].isin(['small_airport', 'medium_airport', 'large_airport'])].copy()
    
    # Categorize heliports
    heliports['category'] = heliports['name'].apply(categorize_heliport)
    
    # Categorize airports by size
    airports['category'] = airports['type'].map({
        'small_airport': 'small',
        'medium_airport': 'medium',
        'large_airport': 'large'
    })
    
    print(f"  Heliports: {len(heliports)} (Hospital: {len(heliports[heliports['category']=='hospital'])}, "
          f"Military: {len(heliports[heliports['category']=='military'])}, "
          f"Private: {len(heliports[heliports['category']=='private'])})")
    print(f"  Airports: {len(airports)} (Large: {len(airports[airports['category']=='large'])}, "
          f"Medium: {len(airports[airports['category']=='medium'])}, "
          f"Small: {len(airports[airports['category']=='small'])})")
    
    return heliports, airports

def filter_by_region(df, center_lat, center_lon, radius_km):
    """Filter data to a specific region"""
    df = df.copy()
    df['distance'] = df.apply(
        lambda r: haversine_distance(r['latitude_deg'], r['longitude_deg'], center_lat, center_lon),
        axis=1
    )
    return df[df['distance'] <= radius_km]

def get_map_id_from_html(html_content):
    """Extract the Leaflet map variable name from HTML"""
    match = re.search(r'var (map_[a-f0-9]+)\s*=\s*L\.map', html_content)
    if match:
        return match.group(1)
    return None

def create_marker_script(map_id, heliports, airports, central_airport_code, central_lat, central_lon):
    """Create JavaScript code to add markers to the map"""
    
    # Marker colors and icons
    marker_configs = {
        'hospital': {'color': '#e41a1c', 'icon': 'H', 'label': 'Hospital Helipad'},
        'military': {'color': '#4daf4a', 'icon': 'M', 'label': 'Military Helipad'},
        'private': {'color': '#377eb8', 'icon': 'P', 'label': 'Private Helipad'},
        'small': {'color': '#984ea3', 'icon': '✈', 'label': 'Small Airport'},
        'medium': {'color': '#ff7f00', 'icon': '✈', 'label': 'Medium Airport'},
        'large': {'color': '#a65628', 'icon': '✈', 'label': 'Large Airport'},
        'central': {'color': '#ffd700', 'icon': '★', 'label': 'Central Airport'}
    }
    
    script_parts = [f"""
    // ============================================
    // HELIPADS AND AIRPORTS LAYER
    // ============================================
    
    // Create layer groups for toggling
    var hospitalHelipads = L.layerGroup();
    var militaryHelipads = L.layerGroup();
    var privateHelipads = L.layerGroup();
    var smallAirports = L.layerGroup();
    var mediumAirports = L.layerGroup();
    var largeAirports = L.layerGroup();
    
    // Custom icon function
    function createCustomIcon(color, icon, size) {{
        return L.divIcon({{
            className: 'custom-marker',
            html: '<div style="background-color: ' + color + '; width: ' + size + 'px; height: ' + size + 'px; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 5px rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: ' + (size*0.5) + 'px;">' + icon + '</div>',
            iconSize: [size, size],
            iconAnchor: [size/2, size/2]
        }});
    }}
    
    // Central airport marker (distinctive gold star)
    var centralIcon = L.divIcon({{
        className: 'central-airport-marker',
        html: '<div style="background: linear-gradient(135deg, #ffd700, #ffaa00); width: 35px; height: 35px; border-radius: 50%; border: 3px solid white; box-shadow: 0 3px 8px rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; color: #333; font-weight: bold; font-size: 18px;">★</div>',
        iconSize: [35, 35],
        iconAnchor: [17.5, 17.5]
    }});
    
    L.marker([{central_lat}, {central_lon}], {{icon: centralIcon}})
        .bindPopup('<b>{central_airport_code}</b><br>Central Airport')
        .bindTooltip('{central_airport_code}', {{permanent: false, direction: 'top'}})
        .addTo({map_id});
"""]
    
    # Add hospital helipads
    for _, row in heliports[heliports['category'] == 'hospital'].iterrows():
        name = str(row['name']).replace("'", "\\'").replace('"', '\\"')
        script_parts.append(f"""
    L.marker([{row['latitude_deg']}, {row['longitude_deg']}], {{
        icon: createCustomIcon('#e41a1c', 'H', 16)
    }}).bindPopup('<b>{name}</b><br>Hospital Helipad').addTo(hospitalHelipads);""")
    
    # Add military helipads
    for _, row in heliports[heliports['category'] == 'military'].iterrows():
        name = str(row['name']).replace("'", "\\'").replace('"', '\\"')
        script_parts.append(f"""
    L.marker([{row['latitude_deg']}, {row['longitude_deg']}], {{
        icon: createCustomIcon('#4daf4a', 'M', 16)
    }}).bindPopup('<b>{name}</b><br>Military Helipad').addTo(militaryHelipads);""")
    
    # Add private helipads
    for _, row in heliports[heliports['category'] == 'private'].iterrows():
        name = str(row['name']).replace("'", "\\'").replace('"', '\\"')
        script_parts.append(f"""
    L.marker([{row['latitude_deg']}, {row['longitude_deg']}], {{
        icon: createCustomIcon('#377eb8', 'P', 14)
    }}).bindPopup('<b>{name}</b><br>Private Helipad').addTo(privateHelipads);""")
    
    # Add airports (excluding central)
    for _, row in airports.iterrows():
        # Get code - prefer local_code, then iata_code, then ident
        code = row.get('local_code', '')
        if pd.isna(code) or code == '' or code == 'nan':
            code = row.get('iata_code', '')
        if pd.isna(code) or code == '' or code == 'nan':
            code = row.get('ident', '')
        code = str(code) if not pd.isna(code) else ''
        
        if code == central_airport_code:
            continue
        name = str(row['name']).replace("'", "\\'").replace('"', '\\"')
        cat = row['category']
        color = marker_configs[cat]['color']
        size = {'small': 12, 'medium': 18, 'large': 22}[cat]
        layer = {'small': 'smallAirports', 'medium': 'mediumAirports', 'large': 'largeAirports'}[cat]
        script_parts.append(f"""
    L.marker([{row['latitude_deg']}, {row['longitude_deg']}], {{
        icon: createCustomIcon('{color}', '✈', {size})
    }}).bindPopup('<b>{code}</b><br>{name}<br>{cat.capitalize()} Airport').addTo({layer});""")
    
    # Add layers to map and create layer control
    script_parts.append(f"""
    
    // Add all layer groups to the map
    hospitalHelipads.addTo({map_id});
    militaryHelipads.addTo({map_id});
    privateHelipads.addTo({map_id});
    smallAirports.addTo({map_id});
    mediumAirports.addTo({map_id});
    largeAirports.addTo({map_id});
    
    // Create layer control
    var overlays = {{
        '<span style=\\"color: #e41a1c;\\">🏥 Hospital Helipads</span>': hospitalHelipads,
        '<span style=\\"color: #4daf4a;\\">🎖️ Military Helipads</span>': militaryHelipads,
        '<span style=\\"color: #377eb8;\\">🚁 Private Helipads</span>': privateHelipads,
        '<span style=\\"color: #984ea3;\\">🛩️ Small Airports</span>': smallAirports,
        '<span style=\\"color: #ff7f00;\\">✈️ Medium Airports</span>': mediumAirports,
        '<span style=\\"color: #a65628;\\">🛫 Large Airports</span>': largeAirports
    }};
    
    L.control.layers(null, overlays, {{collapsed: false, position: 'bottomleft'}}).addTo({map_id});
""")
    
    return '\n'.join(script_parts)

def create_legend_html():
    """Create legend HTML for the markers"""
    return """
    <div style="position: fixed; bottom: 10px; left: 10px; width: 200px; background-color: white; z-index: 9998; 
                border: 2px solid #333; padding: 10px; font-family: Arial; font-size: 11px; border-radius: 5px; box-shadow: 2px 2px 5px rgba(0,0,0,0.3);">
        <h4 style="margin: 0 0 8px 0; color: #333; border-bottom: 1px solid #ddd; padding-bottom: 5px;">Map Legend</h4>
        <div style="margin: 4px 0;"><span style="display: inline-block; width: 16px; height: 16px; background: linear-gradient(135deg, #ffd700, #ffaa00); border-radius: 50%; border: 2px solid white; text-align: center; line-height: 12px; font-size: 10px; color: #333;">★</span> Central Airport</div>
        <div style="margin: 4px 0;"><span style="display: inline-block; width: 14px; height: 14px; background: #e41a1c; border-radius: 50%; color: white; text-align: center; line-height: 14px; font-size: 9px;">H</span> Hospital Helipad</div>
        <div style="margin: 4px 0;"><span style="display: inline-block; width: 14px; height: 14px; background: #4daf4a; border-radius: 50%; color: white; text-align: center; line-height: 14px; font-size: 9px;">M</span> Military Helipad</div>
        <div style="margin: 4px 0;"><span style="display: inline-block; width: 14px; height: 14px; background: #377eb8; border-radius: 50%; color: white; text-align: center; line-height: 14px; font-size: 9px;">P</span> Private Helipad</div>
        <div style="margin: 4px 0;"><span style="display: inline-block; width: 12px; height: 12px; background: #984ea3; border-radius: 50%; color: white; text-align: center; line-height: 12px; font-size: 8px;">✈</span> Small Airport</div>
        <div style="margin: 4px 0;"><span style="display: inline-block; width: 14px; height: 14px; background: #ff7f00; border-radius: 50%; color: white; text-align: center; line-height: 14px; font-size: 10px;">✈</span> Medium Airport</div>
        <div style="margin: 4px 0;"><span style="display: inline-block; width: 16px; height: 16px; background: #a65628; border-radius: 50%; color: white; text-align: center; line-height: 16px; font-size: 11px;">✈</span> Large Airport</div>
    </div>
    """

def update_city_map(city_key, config, heliports, airports):
    """Update a single city map with helipads and airports"""
    map_file = f'map_top10_{city_key}.html'
    
    if not os.path.exists(map_file):
        print(f"  [SKIP] {map_file} not found")
        return False
    
    # Read existing HTML
    with open(map_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Get map ID
    map_id = get_map_id_from_html(html_content)
    if not map_id:
        print(f"  [ERROR] Could not find map ID in {map_file}")
        return False
    
    # Filter helipads and airports for this region
    city_heliports = filter_by_region(heliports, config['center_lat'], config['center_lon'], config['radius_km'])
    city_airports = filter_by_region(airports, config['center_lat'], config['center_lon'], config['radius_km'])
    
    print(f"  {config['name']}: {len(city_heliports)} helipads, {len(city_airports)} airports")
    
    # Remove existing airport markers (the old red plane icons)
    # Look for markers with 'plane' icon and remove them
    html_content = re.sub(
        r'var marker_[a-f0-9]+\s*=\s*L\.marker\([^)]+\)\.addTo\([^)]+\);[\s\S]*?\.bindPopup\([^)]+\);[\s\S]*?\.bindTooltip\([^)]+\);',
        '',
        html_content
    )
    
    # Also remove the old-style markers with plane icons
    html_content = re.sub(
        r'var\s+marker_[a-f0-9]+\s*=\s*L\.marker\(\s*\[[^\]]+\]\s*,\s*\{[^}]*icon[^}]*\}\s*\)[\s\S]*?\.addTo\(\s*' + map_id + r'\s*\);',
        '',
        html_content
    )
    
    # Create marker script
    marker_script = create_marker_script(
        map_id, 
        city_heliports, 
        city_airports, 
        config['airport_code'],
        config['airport_lat'],
        config['airport_lon']
    )
    
    # Create legend
    legend_html = create_legend_html()
    
    # Insert legend into body
    html_content = html_content.replace('</body>', legend_html + '\n</body>')
    
    # Insert marker script before closing script tag
    # Find the last </script> and insert our code before it
    last_script_pos = html_content.rfind('</script>')
    if last_script_pos != -1:
        html_content = html_content[:last_script_pos] + marker_script + '\n' + html_content[last_script_pos:]
    
    # Write updated HTML
    with open(map_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"  [OK] Updated {map_file}")
    return True

def update_national_map(heliports, airports):
    """Update the national map with helipads and airports"""
    map_file = 'map_top10_national.html'
    
    if not os.path.exists(map_file):
        print(f"  [SKIP] {map_file} not found")
        return False
    
    # Read existing HTML
    with open(map_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Get map ID
    map_id = get_map_id_from_html(html_content)
    if not map_id:
        print(f"  [ERROR] Could not find map ID in {map_file}")
        return False
    
    # For national map, combine all city regions
    all_heliports = pd.DataFrame()
    all_airports = pd.DataFrame()
    
    for city_key, config in CITIES.items():
        city_heliports = filter_by_region(heliports, config['center_lat'], config['center_lon'], config['radius_km'])
        city_airports = filter_by_region(airports, config['center_lat'], config['center_lon'], config['radius_km'])
        all_heliports = pd.concat([all_heliports, city_heliports])
        all_airports = pd.concat([all_airports, city_airports])
    
    # Remove duplicates
    all_heliports = all_heliports.drop_duplicates(subset=['ident'])
    all_airports = all_airports.drop_duplicates(subset=['ident'])
    
    print(f"  National: {len(all_heliports)} helipads, {len(all_airports)} airports total")
    
    # Remove existing airport markers
    html_content = re.sub(
        r'var\s+marker_[a-f0-9]+\s*=\s*L\.marker\(\s*\[[^\]]+\]\s*,\s*\{[^}]*icon[^}]*\}\s*\)[\s\S]*?\.addTo\(\s*' + map_id + r'\s*\);',
        '',
        html_content
    )
    
    # Create combined script for all cities' central airports
    script_parts = [f"""
    // ============================================
    // HELIPADS AND AIRPORTS LAYER - NATIONAL
    // ============================================
    
    // Create layer groups for toggling
    var hospitalHelipads = L.layerGroup();
    var militaryHelipads = L.layerGroup();
    var privateHelipads = L.layerGroup();
    var smallAirports = L.layerGroup();
    var mediumAirports = L.layerGroup();
    var largeAirports = L.layerGroup();
    
    // Custom icon function
    function createCustomIcon(color, icon, size) {{
        return L.divIcon({{
            className: 'custom-marker',
            html: '<div style="background-color: ' + color + '; width: ' + size + 'px; height: ' + size + 'px; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 5px rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: ' + (size*0.5) + 'px;">' + icon + '</div>',
            iconSize: [size, size],
            iconAnchor: [size/2, size/2]
        }});
    }}
    
    // Central airport icon (distinctive gold star)
    var centralIcon = L.divIcon({{
        className: 'central-airport-marker',
        html: '<div style="background: linear-gradient(135deg, #ffd700, #ffaa00); width: 35px; height: 35px; border-radius: 50%; border: 3px solid white; box-shadow: 0 3px 8px rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; color: #333; font-weight: bold; font-size: 18px;">★</div>',
        iconSize: [35, 35],
        iconAnchor: [17.5, 17.5]
    }});
"""]
    
    # Add central airports for each city
    central_codes = set()
    for city_key, config in CITIES.items():
        central_codes.add(config['airport_code'])
        script_parts.append(f"""
    L.marker([{config['airport_lat']}, {config['airport_lon']}], {{icon: centralIcon}})
        .bindPopup('<b>{config['airport_code']}</b><br>{config['name']} Central Airport')
        .bindTooltip('{config['airport_code']}', {{permanent: false, direction: 'top'}})
        .addTo({map_id});""")
    
    # Add hospital helipads
    for _, row in all_heliports[all_heliports['category'] == 'hospital'].iterrows():
        name = str(row['name']).replace("'", "\\'").replace('"', '\\"')
        script_parts.append(f"""
    L.marker([{row['latitude_deg']}, {row['longitude_deg']}], {{
        icon: createCustomIcon('#e41a1c', 'H', 14)
    }}).bindPopup('<b>{name}</b><br>Hospital Helipad').addTo(hospitalHelipads);""")
    
    # Add military helipads
    for _, row in all_heliports[all_heliports['category'] == 'military'].iterrows():
        name = str(row['name']).replace("'", "\\'").replace('"', '\\"')
        script_parts.append(f"""
    L.marker([{row['latitude_deg']}, {row['longitude_deg']}], {{
        icon: createCustomIcon('#4daf4a', 'M', 14)
    }}).bindPopup('<b>{name}</b><br>Military Helipad').addTo(militaryHelipads);""")
    
    # Add private helipads
    for _, row in all_heliports[all_heliports['category'] == 'private'].iterrows():
        name = str(row['name']).replace("'", "\\'").replace('"', '\\"')
        script_parts.append(f"""
    L.marker([{row['latitude_deg']}, {row['longitude_deg']}], {{
        icon: createCustomIcon('#377eb8', 'P', 12)
    }}).bindPopup('<b>{name}</b><br>Private Helipad').addTo(privateHelipads);""")
    
    # Add airports (excluding central ones)
    for _, row in all_airports.iterrows():
        # Get code - prefer local_code, then iata_code, then ident
        code = row.get('local_code', '')
        if pd.isna(code) or code == '' or code == 'nan':
            code = row.get('iata_code', '')
        if pd.isna(code) or code == '' or code == 'nan':
            code = row.get('ident', '')
        code = str(code) if not pd.isna(code) else ''
        
        if code in central_codes:
            continue
        name = str(row['name']).replace("'", "\\'").replace('"', '\\"')
        cat = row['category']
        color = {'small': '#984ea3', 'medium': '#ff7f00', 'large': '#a65628'}[cat]
        size = {'small': 10, 'medium': 14, 'large': 18}[cat]
        layer = {'small': 'smallAirports', 'medium': 'mediumAirports', 'large': 'largeAirports'}[cat]
        script_parts.append(f"""
    L.marker([{row['latitude_deg']}, {row['longitude_deg']}], {{
        icon: createCustomIcon('{color}', '✈', {size})
    }}).bindPopup('<b>{code}</b><br>{name}<br>{cat.capitalize()} Airport').addTo({layer});""")
    
    # Add layers to map and create layer control
    script_parts.append(f"""
    
    // Add all layer groups to the map
    hospitalHelipads.addTo({map_id});
    militaryHelipads.addTo({map_id});
    privateHelipads.addTo({map_id});
    smallAirports.addTo({map_id});
    mediumAirports.addTo({map_id});
    largeAirports.addTo({map_id});
    
    // Create layer control
    var overlays = {{
        '<span style=\\"color: #e41a1c;\\">🏥 Hospital Helipads</span>': hospitalHelipads,
        '<span style=\\"color: #4daf4a;\\">🎖️ Military Helipads</span>': militaryHelipads,
        '<span style=\\"color: #377eb8;\\">🚁 Private Helipads</span>': privateHelipads,
        '<span style=\\"color: #984ea3;\\">🛩️ Small Airports</span>': smallAirports,
        '<span style=\\"color: #ff7f00;\\">✈️ Medium Airports</span>': mediumAirports,
        '<span style=\\"color: #a65628;\\">🛫 Large Airports</span>': largeAirports
    }};
    
    L.control.layers(null, overlays, {{collapsed: false, position: 'bottomleft'}}).addTo({map_id});
""")
    
    marker_script = '\n'.join(script_parts)
    
    # Create legend
    legend_html = create_legend_html()
    
    # Insert legend into body
    html_content = html_content.replace('</body>', legend_html + '\n</body>')
    
    # Insert marker script before closing script tag
    last_script_pos = html_content.rfind('</script>')
    if last_script_pos != -1:
        html_content = html_content[:last_script_pos] + marker_script + '\n' + html_content[last_script_pos:]
    
    # Write updated HTML
    with open(map_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"  [OK] Updated {map_file}")
    return True

def main():
    print("\n" + "="*70)
    print("UPDATING MAPS WITH HELIPADS AND AIRPORTS")
    print("="*70)
    
    # Load data
    heliports, airports = load_airport_data()
    
    # Update national map
    print("\n--- UPDATING NATIONAL MAP ---")
    update_national_map(heliports, airports)
    
    # Update city maps
    print("\n--- UPDATING CITY MAPS ---")
    for city_key, config in CITIES.items():
        update_city_map(city_key, config, heliports, airports)
    
    print("\n" + "="*70)
    print("COMPLETED")
    print("="*70)
    print("\nMarker Legend:")
    print("  ★ Gold  = Central Airport (primary hub)")
    print("  H Red   = Hospital Helipad")
    print("  M Green = Military Helipad")
    print("  P Blue  = Private Helipad")
    print("  ✈ Purple = Small Airport")
    print("  ✈ Orange = Medium Airport")
    print("  ✈ Brown  = Large Airport")

if __name__ == '__main__':
    main()
