# Visual Reference Guide - Map Icons

## Quick Icon Reference

### Helipads (Categorized by Type)

```
┌─────────────────────────────────────────────────────────┐
│                    HOSPITAL HELIPAD                     │
│  🔴 ➕  Red plus icon                                    │
│                                                         │
│  Identification Criteria:                              │
│  • Name contains: "hospital", "medical", "health"      │
│                                                         │
│  Example: "St. Mary's Hospital Helipad"               │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                    MILITARY HELIPAD                     │
│  🟢 🛡️  Green shield icon                               │
│                                                         │
│  Identification Criteria:                              │
│  • Ownership = "military"  OR                          │
│  • Name contains: "air force", "army", "navy", "marine"│
│                                                         │
│  Example: "Fort Bragg Army Airfield Helipad"          │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                    PRIVATE HELIPAD                      │
│  ⚫ 🚁  Gray helicopter icon                             │
│                                                         │
│  Identification Criteria:                              │
│  • All helipads not classified as hospital/military    │
│                                                         │
│  Example: "Corporate Tower Helipad", "Private Estate"  │
└─────────────────────────────────────────────────────────┘
```

### Airports

```
┌─────────────────────────────────────────────────────────┐
│                    MAIN AIRPORT                         │
│  🔴 ✈️  Dark red plane icon                             │
│  ⚠️  APPEARS ON TOP OF ALL OTHER MARKERS                │
│                                                         │
│  Cities with main airports (7 total):                  │
│  • LAX  - Los Angeles International                    │
│  • JFK  - John F. Kennedy International                │
│  • ORD  - O'Hare International (Chicago)               │
│  • DFW  - Dallas/Fort Worth International              │
│  • IAH  - George Bush Intercontinental (Houston)       │
│  • MIA  - Miami International                          │
│  • SFO  - San Francisco International                  │
│                                                         │
│  Popup Label: "MAIN AIRPORT: [CODE]"                   │
│  Tooltip: "MAIN: [CODE]"                               │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                    OTHER AIRPORT                        │
│  🔵 ✈️  Blue plane icon                                 │
│                                                         │
│  Includes:                                             │
│  • Regional airports                                   │
│  • Private airports                                    │
│  • Municipal airports                                  │
│  • General aviation airports                           │
│                                                         │
│  Example: "Burbank Airport", "Teterboro", "Midway"    │
│  Popup Label: "[CODE] - [NAME]"                        │
└─────────────────────────────────────────────────────────┘
```

## Map Layers (Rendering Order)

```
Visual Priority (Top to Bottom):

    ┌─────────────────────────────────┐
    │  🔴 MAIN AIRPORTS (Dark Red)    │  ← HIGHEST PRIORITY
    ├─────────────────────────────────┤     Always visible on top
    │  🔵 Other Airports (Blue)       │
    ├─────────────────────────────────┤
    │  🟢 Military Helipads (Green)   │
    ├─────────────────────────────────┤
    │  🔴 Hospital Helipads (Red)     │
    ├─────────────────────────────────┤
    │  ⚫ Private Helipads (Gray)     │
    ├─────────────────────────────────┤
    │  📊 Zip Code Polygons (Color)   │  ← BASE LAYER
    └─────────────────────────────────┘
```

## Color Palette

```css
/* Main Airports */
--main-airport: #A52A2A;        /* darkred */

/* Other Airports */
--other-airport: #0000FF;       /* blue */

/* Hospital Helipads */
--hospital: #FF0000;            /* red */

/* Military Helipads */
--military: #008000;            /* green */

/* Private Helipads */
--private: #808080;             /* gray */

/* Background Zip Codes */
--zip-gradient: #fed976 → #800026;  /* yellow to dark red */
```

## Interactive Features

### Hover (Tooltip)
```
Hospital Helipad:   "Hospital: [Name]"
Military Helipad:   "Military: [Name]"
Private Helipad:    "Private: [Name]"
Other Airport:      "[CODE]: [Name]"
Main Airport:       "MAIN: [CODE]"
```

### Click (Popup)
```
Hospital Helipad:
  ┌──────────────────────────┐
  │  Hospital Helipad        │
  │  [Full Name]             │
  │  [City]                  │
  └──────────────────────────┘

Military Helipad:
  ┌──────────────────────────┐
  │  Military Helipad        │
  │  [Full Name]             │
  │  [City]                  │
  └──────────────────────────┘

Private Helipad:
  ┌──────────────────────────┐
  │  Private Helipad         │
  │  [Full Name]             │
  │  [City]                  │
  └──────────────────────────┘

Other Airport:
  ┌──────────────────────────┐
  │  [CODE]                  │
  │  [Full Name]             │
  │  [City]                  │
  └──────────────────────────┘

Main Airport:
  ┌──────────────────────────┐
  │  MAIN AIRPORT: [CODE]    │
  │  [City Name]             │
  └──────────────────────────┘
```

## National vs City Maps

### National Map
```
Scope:         Entire United States
Airports:      All 7 main airports (dark red)
Other:         All airports and helipads nationwide
Filter:        None - shows everything
Zoom:          4 (country-level view)
```

### City-Specific Maps
```
Scope:         Single metro area
Airports:      1 main airport (dark red) for that city
Other:         Only facilities within city radius (100-180km)
Filter:        Geographic distance-based
Zoom:          10 (city-level view)

Examples:
  • New York:       180km radius from center
  • Los Angeles:    100km radius from center
  • San Francisco:  100km radius from center
```

## Real-World Example Scenarios

### Scenario 1: Emergency Medical Planning
```
User zooms into Los Angeles map
Sees: Multiple red ➕ hospital helipads
Can: Identify emergency medical infrastructure
Use: Plan helicopter ambulance routes
```

### Scenario 2: Aviation Infrastructure Analysis
```
User views national map
Sees: Dark red LAX, JFK, ORD (main hubs)
      Blue secondary airports
      Gray private helipads
Can: Understand complete aviation network
Use: Assess connectivity and coverage
```

### Scenario 3: Security Assessment
```
User views city map
Sees: Green 🛡️ military helipads
      Blue other airports
Can: Identify military aviation assets
Use: Security planning and awareness
```

## Technical Notes

### Icon Libraries
- FontAwesome icons used via Folium integration
- Prefix: 'fa' for all icons
- Icons: 'plane', 'helicopter', 'plus', 'shield'

### Performance Considerations
- Helipads rendered first (appear below)
- Main airports rendered last (appear above)
- Ensures critical infrastructure always visible
- Large datasets may take time to render

### Browser Compatibility
- Works on all modern browsers
- Interactive tooltips and popups
- Zoom and pan functionality
- Mobile-responsive design

---

**Visual Style:** Clear, intuitive, professional
**Color Scheme:** Purposeful, psychology-based
**Icon Set:** Recognizable, industry-standard
**Accessibility:** High contrast, distinct colors
