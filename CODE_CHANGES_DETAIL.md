# Detailed Code Changes for Helipad and Airport Visualization

## Key Changes Overview

### 1. Main Airport Icon Color Change

**Before:**
```python
# Airport marker
folium.Marker(
    [config['airport_lat'], config['airport_lon']],
    popup=f"<b>{config['airport_code']}</b>",
    icon=folium.Icon(color='red', icon='plane', prefix='fa')
).add_to(m)
```

**After:**
```python
# Add MAIN airport LAST (so it appears on top) - in dark red
folium.Marker(
    [config['airport_lat'], config['airport_lon']],
    popup=f"<b>MAIN AIRPORT: {config['airport_code']}</b>",
    icon=folium.Icon(color='darkred', icon='plane', prefix='fa'),
    tooltip=f"MAIN: {config['airport_code']}"
).add_to(m)
```

**Changes:**
- Color changed from `'red'` to `'darkred'`
- Popup updated to include "MAIN AIRPORT:" prefix
- Added tooltip for hover display
- Positioned LAST in rendering order (appears on top)

---

### 2. Added Helipad and Airport Filtering Logic

**New Code Added to Both Functions:**

```python
# Add airports and helipads
if not df_airports.empty:
    # Get all main airport codes
    main_airport_codes = [config['airport_code'] for config in CITIES.values()]
    
    # Filter helipads by category
    df_helipads = df_airports[df_airports['facility_type'].str.contains('HELIPORT', case=False, na=False)].copy()
    df_other_airports = df_airports[~df_airports['facility_type'].str.contains('HELIPORT', case=False, na=False)].copy()
    
    # Categorize helipads
    def categorize_helipad(row):
        name_lower = str(row['name']).lower()
        ownership = str(row['ownership']).lower()
        use = str(row['use']).lower()
        
        # Hospital helipads
        if 'hospital' in name_lower or 'medical' in name_lower or 'health' in name_lower:
            return 'hospital'
        # Military helipads
        elif 'military' in ownership or 'air force' in name_lower or 'army' in name_lower or 'navy' in name_lower or 'marine' in name_lower:
            return 'military'
        # Private helipads
        else:
            return 'private'
    
    df_helipads['category'] = df_helipads.apply(categorize_helipad, axis=1)
```

---

### 3. Hospital Helipad Visualization

```python
# Add hospital helipads (red cross)
for _, row in df_helipads[df_helipads['category'] == 'hospital'].iterrows():
    folium.Marker(
        [row['lat'], row['lon']],
        popup=f"<b>Hospital Helipad</b><br>{row['name']}<br>{row['city']}",
        icon=folium.Icon(color='red', icon='plus', prefix='fa'),
        tooltip=f"Hospital: {row['name']}"
    ).add_to(m)
```

**Icon:** Red plus sign (medical cross)
**Purpose:** Easy identification of hospital helipads for emergency medical services

---

### 4. Military Helipad Visualization

```python
# Add military helipads (green)
for _, row in df_helipads[df_helipads['category'] == 'military'].iterrows():
    folium.Marker(
        [row['lat'], row['lon']],
        popup=f"<b>Military Helipad</b><br>{row['name']}<br>{row['city']}",
        icon=folium.Icon(color='green', icon='shield', prefix='fa'),
        tooltip=f"Military: {row['name']}"
    ).add_to(m)
```

**Icon:** Green shield
**Purpose:** Distinguish military facilities from civilian aviation

---

### 5. Private Helipad Visualization

```python
# Add private helipads (gray)
for _, row in df_helipads[df_helipads['category'] == 'private'].iterrows():
    folium.Marker(
        [row['lat'], row['lon']],
        popup=f"<b>Private Helipad</b><br>{row['name']}<br>{row['city']}",
        icon=folium.Icon(color='gray', icon='helicopter', prefix='fa'),
        tooltip=f"Private: {row['name']}"
    ).add_to(m)
```

**Icon:** Gray helicopter
**Purpose:** Show private helipads with subtle coloring

---

### 6. Other Airports Visualization

```python
# Add other airports (not main ones, not helipads) - blue
for _, row in df_other_airports[~df_other_airports['code'].isin(main_airport_codes)].iterrows():
    folium.Marker(
        [row['lat'], row['lon']],
        popup=f"<b>{row['code']}</b><br>{row['name']}<br>{row['city']}",
        icon=folium.Icon(color='blue', icon='plane', prefix='fa'),
        tooltip=f"{row['code']}: {row['name']}"
    ).add_to(m)
```

**Icon:** Blue plane
**Purpose:** Show secondary airports distinct from main airports (dark red)

---

### 7. City Maps Geographic Filtering

**New code added to city-specific maps only:**

```python
# Filter airports/helipads near this city (within radius)
df_airports_city = df_airports.copy()
df_airports_city['dist_to_city'] = df_airports_city.apply(
    lambda r: haversine_distance(r['lat'], r['lon'], config['center_lat'], config['center_lon']),
    axis=1
)
df_airports_city = df_airports_city[df_airports_city['dist_to_city'] <= config['radius_km']]
```

**Purpose:** Only show facilities relevant to each city's geographic area

---

### 8. Function Signature Update

**create_city_maps function:**

**Before:**
```python
def create_city_maps(df_top10, df_all):
```

**After:**
```python
def create_city_maps(df_top10, df_all, df_airports):
```

**Main execution section:**

**Before:**
```python
create_city_maps(df_top10, df_all)
```

**After:**
```python
create_city_maps(df_top10, df_all, df_airports)
```

---

## Color Scheme Summary

| Facility | Color | Rationale |
|----------|-------|-----------|
| Main Airport (LAX, JFK, etc.) | Dark Red | High importance, central hub |
| Hospital Helipad | Red | Medical emergency, universal red cross |
| Military Helipad | Green | Military/defense association |
| Private Helipad | Gray | Neutral, low visual priority |
| Other Airport | Blue | Standard aviation color, secondary importance |

---

## Rendering Order (Bottom to Top)

1. Zip code polygons (choropleth)
2. Private helipads (gray)
3. Hospital helipads (red)
4. Military helipads (green)
5. Other airports (blue)
6. **Main airports (dark red) - LAST, appears on top**

This ensures the most important facilities (main airports) are always visible and not obscured by other markers.

---

## Debug Output Added

Both map functions now print statistics:

```python
print(f"  Added {len(df_helipads[df_helipads['category'] == 'hospital'])} hospital helipads")
print(f"  Added {len(df_helipads[df_helipads['category'] == 'military'])} military helipads")
print(f"  Added {len(df_helipads[df_helipads['category'] == 'private'])} private helipads")
print(f"  Added {len(df_other_airports[~df_other_airports['code'].isin(main_airport_codes)])} other airports")
```

This helps verify the data is being loaded and categorized correctly.
