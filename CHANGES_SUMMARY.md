# Map Enhancement: Helipads and Airports Addition

## Summary of Changes

This document describes the modifications made to `top10_richest_analysis.py` to add helipads (categorized by type) and other airports to the maps, with the central airport in a distinct color.

## Changes Made

### 1. National Map Function (`create_national_map`)

**Added helipad categorization and visualization:**
- Hospital Helipads: Red icon with plus sign (`icon='plus'`)
- Military Helipads: Green icon with shield (`icon='shield'`)
- Private Helipads: Gray icon with helicopter (`icon='helicopter'`)

**Added other airports:**
- Other airports (non-main, non-helipad): Blue plane icons
- Filtered out main city airports to avoid duplicates

**Modified main airport display:**
- Changed from `color='red'` to `color='darkred'` 
- Updated popup label to "MAIN AIRPORT: [CODE]"
- Updated tooltip to "MAIN: [CODE]"
- Main airports are added LAST so they appear on top of other markers

**Categorization Logic:**
```
Hospital: Name contains 'hospital', 'medical', or 'health'
Military: Ownership is 'military' OR name contains military terms
Private: All other helipads
```

### 2. City-Specific Maps Function (`create_city_maps`)

**Updated function signature:**
- Added `df_airports` parameter to receive airport data

**Added geographic filtering:**
- Filters airports/helipads within the city's radius (using haversine_distance)
- Only shows facilities relevant to each city's area

**Implemented same categorization as national map:**
- Hospital helipads: Red with plus icon
- Military helipads: Green with shield icon
- Private helipads: Gray with helicopter icon
- Other airports: Blue with plane icon
- Main airport: Dark red with plane icon

**Main airport distinction:**
- Main airport for each city rendered in dark red
- Added LAST to appear on top of all other markers

### 3. Main Execution Section

**Updated function call:**
- Changed `create_city_maps(df_top10, df_all)` 
- To: `create_city_maps(df_top10, df_all, df_airports)`

## Icon Legend

| Facility Type | Color | Icon | Symbol |
|--------------|-------|------|--------|
| Hospital Helipad | Red | plus | ➕ |
| Military Helipad | Green | shield | 🛡️ |
| Private Helipad | Gray | helicopter | 🚁 |
| Other Airport | Blue | plane | ✈️ |
| Main Airport | Dark Red | plane | ✈️ |

## Visual Hierarchy

1. **Zip code polygons** - Background layer with score-based coloring
2. **Private helipads** - Gray, subtle presence
3. **Hospital helipads** - Red, medical importance
4. **Military helipads** - Green, security importance
5. **Other airports** - Blue, secondary airports
6. **Main airports** - Dark red, highest priority (rendered last)

## Benefits

1. **Clear visual distinction**: Main airports stand out in dark red vs blue secondary airports
2. **Categorized helipads**: Different colors help identify hospital, military, and private facilities
3. **Geographic relevance**: City maps only show facilities within the city's radius
4. **Comprehensive coverage**: All aviation facilities are now visible on the maps
5. **Layered rendering**: Main airports appear on top for easy identification

## Data Requirements

The script expects airport data from `AIRPORTS_FILE` with these columns:
- `name`: Facility name
- `facility_type`: Type (used to identify "HELIPORT")
- `ownership`: Ownership type (used for military categorization)
- `use`: Usage type
- `lat` (ARP Latitude DD): Latitude
- `lon` (ARP Longitude DD): Longitude
- `city`: City name
- `code` (Loc Id): Airport code

## Next Steps

To regenerate the maps with these changes:
1. Ensure all data files are in place:
   - `../all-airport-data.xlsx`
   - `../22zpallagi.csv`
   - `../new_folder/cache_*.csv/gpkg/json`
2. Run: `python3 top10_richest_analysis.py`
3. Maps will be generated as HTML files in the current directory
