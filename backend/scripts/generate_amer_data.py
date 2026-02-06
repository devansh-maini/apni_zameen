"""
Generate comprehensive land record data for villages near Amer, Jaipur, Rajasthan.
Includes: Kookas, Brahmpuri, Amer, Jaisinghpura Khor, and Kukas Khurd.

Features:
- 500+ land records with owner details
- Village boundaries (GeoJSON)
- Plot boundaries (GeoJSON)
- CSV export with deliberate data mismatches
- Hindi and English names
"""

import json
import csv
import random
import uuid
import os
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from dataclasses import dataclass, field, asdict
import math

# ==========================================
# Configuration
# ==========================================

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "amer_region")

# Villages near Amer, Jaipur with approximate coordinates
VILLAGES = [
    {
        "code": "305001",
        "name_en": "Kookas",
        "name_hi": "कूकस",
        "center": (75.905678, 27.050999),  # lon, lat
        "area_hectares": 1733,
        "tehsil": "Amer",
        "district": "Jaipur",
        "state": "Rajasthan",
        "pin_code": "302028"
    },
    {
        "code": "305002",
        "name_en": "Brahmpuri",
        "name_hi": "ब्रह्मपुरी",
        "center": (75.8523, 26.9876),
        "area_hectares": 890,
        "tehsil": "Amer",
        "district": "Jaipur",
        "state": "Rajasthan",
        "pin_code": "302002"
    },
    {
        "code": "305003",
        "name_en": "Amer",
        "name_hi": "आमेर",
        "center": (75.8513, 26.9855),
        "area_hectares": 1250,
        "tehsil": "Amer",
        "district": "Jaipur",
        "state": "Rajasthan",
        "pin_code": "302028"
    },
    {
        "code": "305004",
        "name_en": "Jaisinghpura Khor",
        "name_hi": "जयसिंहपुरा खोर",
        "center": (75.8789, 27.0234),
        "area_hectares": 1120,
        "tehsil": "Amer",
        "district": "Jaipur",
        "state": "Rajasthan",
        "pin_code": "302028"
    },
    {
        "code": "305005",
        "name_en": "Kukas Khurd",
        "name_hi": "कूकस खुर्द",
        "center": (75.9123, 27.0412),
        "area_hectares": 650,
        "tehsil": "Amer",
        "district": "Jaipur",
        "state": "Rajasthan",
        "pin_code": "302028"
    },
]

# Hindi names for realistic owner data
HINDI_FIRST_NAMES_MALE = [
    "राम", "श्याम", "मोहन", "सोहन", "गोपाल", "हरि", "कृष्ण",
    "राजेश", "सुरेश", "महेश", "दिनेश", "रमेश", "विनोद", "अनिल",
    "संजय", "विजय", "अजय", "राजू", "बाबू", "किशन", "लालचंद",
    "भगवान", "नारायण", "दामोदर", "गणेश", "हनुमान", "बलराम"
]

HINDI_FIRST_NAMES_FEMALE = [
    "सीता", "गीता", "राधा", "लक्ष्मी", "पार्वती", "सरस्वती", "दुर्गा",
    "कमला", "सुमित्रा", "शकुंतला", "सावित्री", "उर्मिला", "मंजू", "रेखा"
]

HINDI_LAST_NAMES = [
    "शर्मा", "वर्मा", "सिंह", "यादव", "गुप्ता", "पटेल", "राय",
    "त्रिपाठी", "पांडेय", "मिश्रा", "तिवारी", "दुबे", "चौहान",
    "मीणा", "गुर्जर", "जाट", "राजपूत", "सैनी", "कुमावत", "जांगिड़"
]

# English transliteration mapping
NAME_TRANSLITERATION = {
    "राम": "Ram", "श्याम": "Shyam", "मोहन": "Mohan", "सोहन": "Sohan",
    "गोपाल": "Gopal", "हरि": "Hari", "कृष्ण": "Krishna", "राजेश": "Rajesh",
    "सुरेश": "Suresh", "महेश": "Mahesh", "दिनेश": "Dinesh", "रमेश": "Ramesh",
    "विनोद": "Vinod", "अनिल": "Anil", "संजय": "Sanjay", "विजय": "Vijay",
    "अजय": "Ajay", "राजू": "Raju", "बाबू": "Babu", "किशन": "Kishan",
    "लालचंद": "Lalchand", "भगवान": "Bhagwan", "नारायण": "Narayan",
    "दामोदर": "Damodar", "गणेश": "Ganesh", "हनुमान": "Hanuman", "बलराम": "Balram",
    "सीता": "Sita", "गीता": "Geeta", "राधा": "Radha", "लक्ष्मी": "Lakshmi",
    "पार्वती": "Parvati", "सरस्वती": "Saraswati", "दुर्गा": "Durga",
    "कमला": "Kamla", "सुमित्रा": "Sumitra", "शकुंतला": "Shakuntala",
    "सावित्री": "Savitri", "उर्मिला": "Urmila", "मंजू": "Manju", "रेखा": "Rekha",
    "शर्मा": "Sharma", "वर्मा": "Verma", "सिंह": "Singh", "यादव": "Yadav",
    "गुप्ता": "Gupta", "पटेल": "Patel", "राय": "Rai", "त्रिपाठी": "Tripathi",
    "पांडेय": "Pandey", "मिश्रा": "Mishra", "तिवारी": "Tiwari", "दुबे": "Dubey",
    "चौहान": "Chauhan", "मीणा": "Meena", "गुर्जर": "Gurjar", "जाट": "Jat",
    "राजपूत": "Rajput", "सैनी": "Saini", "कुमावत": "Kumawat", "जांगिड़": "Jangid"
}

# Land use types
LAND_USE_TYPES = [
    ("कृषि भूमि", "Agricultural Land"),
    ("आवासीय", "Residential"),
    ("वाणिज्यिक", "Commercial"),
    ("बंजर", "Barren"),
    ("वन भूमि", "Forest Land"),
    ("चारागाह", "Grazing Land"),
]

# ==========================================
# Data Classes
# ==========================================

@dataclass
class LandRecord:
    """Represents a single land record/parcel."""
    record_id: str
    plot_id: str
    khasra_number: str
    khata_number: str
    village_code: str
    village_name_en: str
    village_name_hi: str
    tehsil: str
    district: str
    state: str
    
    # Owner details
    owner_name_hi: str
    owner_name_en: str
    father_name_hi: str
    father_name_en: str
    owner_address: str
    
    # Area details
    area_hectares: float
    area_bigha: float  # Local unit (1 Bigha ≈ 0.25 hectares in Rajasthan)
    area_sqm: float
    
    # Geometry (WKT format)
    plot_geometry_wkt: str
    centroid_lon: float
    centroid_lat: float
    
    # Land details
    land_use_hi: str
    land_use_en: str
    soil_type: str
    irrigation_source: str
    
    # Record metadata
    mutation_date: str
    last_updated: str
    record_source: str
    
    # Discrepancy flags (for testing)
    has_area_mismatch: bool = False
    has_name_mismatch: bool = False
    mismatch_details: str = ""


# ==========================================
# Geometry Generation
# ==========================================

def generate_village_boundary(center: Tuple[float, float], area_hectares: float) -> List[List[float]]:
    """Generate an irregular polygon representing village boundary."""
    lon, lat = center
    # Approximate radius based on area (assuming roughly circular)
    radius_km = math.sqrt(area_hectares / 100 / math.pi)
    radius_deg = radius_km / 111  # Rough conversion to degrees
    
    # Generate irregular polygon with 8-12 vertices
    num_vertices = random.randint(8, 12)
    angles = sorted([random.uniform(0, 2 * math.pi) for _ in range(num_vertices)])
    
    coords = []
    for angle in angles:
        # Add randomness to radius for irregular shape
        r = radius_deg * random.uniform(0.7, 1.3)
        x = lon + r * math.cos(angle)
        y = lat + r * math.sin(angle)
        coords.append([round(x, 6), round(y, 6)])
    
    # Close the polygon
    coords.append(coords[0])
    return coords


def generate_plot_polygon(center: Tuple[float, float], area_sqm: float) -> List[List[float]]:
    """Generate a quadrilateral plot polygon."""
    lon, lat = center
    # Convert area to approximate side length
    side_m = math.sqrt(area_sqm)
    side_deg = side_m / 111000  # Rough conversion
    
    # Generate irregular quadrilateral
    offsets = [
        (random.uniform(-side_deg, -side_deg * 0.3), random.uniform(-side_deg, -side_deg * 0.3)),
        (random.uniform(side_deg * 0.3, side_deg), random.uniform(-side_deg, -side_deg * 0.3)),
        (random.uniform(side_deg * 0.3, side_deg), random.uniform(side_deg * 0.3, side_deg)),
        (random.uniform(-side_deg, -side_deg * 0.3), random.uniform(side_deg * 0.3, side_deg)),
    ]
    
    coords = [[round(lon + dx, 6), round(lat + dy, 6)] for dx, dy in offsets]
    coords.append(coords[0])  # Close polygon
    return coords


def polygon_to_wkt(coords: List[List[float]]) -> str:
    """Convert coordinate list to WKT POLYGON."""
    coord_str = ", ".join([f"{c[0]} {c[1]}" for c in coords])
    return f"POLYGON(({coord_str}))"


def calculate_centroid(coords: List[List[float]]) -> Tuple[float, float]:
    """Calculate centroid of polygon."""
    x_sum = sum(c[0] for c in coords[:-1])  # Exclude closing point
    y_sum = sum(c[1] for c in coords[:-1])
    n = len(coords) - 1
    return (round(x_sum / n, 6), round(y_sum / n, 6))


# ==========================================
# Name Generation
# ==========================================

def generate_hindi_name(is_female: bool = False) -> Tuple[str, str]:
    """Generate Hindi name and its English transliteration."""
    if is_female:
        first = random.choice(HINDI_FIRST_NAMES_FEMALE)
    else:
        first = random.choice(HINDI_FIRST_NAMES_MALE)
    last = random.choice(HINDI_LAST_NAMES)
    
    hindi_name = f"{first} {last}"
    
    # Transliterate
    first_en = NAME_TRANSLITERATION.get(first, first)
    last_en = NAME_TRANSLITERATION.get(last, last)
    english_name = f"{first_en} {last_en}"
    
    return hindi_name, english_name


# ==========================================
# Data Generation
# ==========================================

def generate_land_records(num_records: int = 500, mismatch_rate: float = 0.15) -> Tuple[List[LandRecord], List[Dict]]:
    """
    Generate synthetic land records with deliberate mismatches.
    
    Args:
        num_records: Total number of records to generate
        mismatch_rate: Percentage of records with deliberate mismatches (0.0 - 1.0)
    
    Returns:
        Tuple of (list of LandRecord objects, list of village boundary dicts)
    """
    records = []
    village_boundaries = []
    
    # Generate village boundaries first
    for village in VILLAGES:
        boundary_coords = generate_village_boundary(village["center"], village["area_hectares"])
        village_boundaries.append({
            "code": village["code"],
            "name_en": village["name_en"],
            "name_hi": village["name_hi"],
            "tehsil": village["tehsil"],
            "district": village["district"],
            "boundary": boundary_coords
        })
    
    # Distribute records across villages
    records_per_village = num_records // len(VILLAGES)
    extra_records = num_records % len(VILLAGES)
    
    record_count = 0
    for idx, village in enumerate(VILLAGES):
        # Add extra records to first villages
        village_records = records_per_village + (1 if idx < extra_records else 0)
        
        for i in range(village_records):
            record_count += 1
            
            # Generate unique IDs
            record_id = str(uuid.uuid4()).replace("-", "")[:16]
            khasra_num = random.randint(1, 999)
            khata_num = random.randint(1, 500)
            plot_id = f"{village['code']}/{khasra_num}/{i + 1}"
            
            # Generate owner details
            is_female = random.random() < 0.2  # 20% female owners
            owner_hi, owner_en = generate_hindi_name(is_female)
            father_hi, father_en = generate_hindi_name(is_female=False)
            
            # Generate area (typical plot sizes in Rajasthan: 0.1 - 5 hectares)
            area_hectares = round(random.uniform(0.1, 5.0), 4)
            area_bigha = round(area_hectares * 4, 2)  # 1 hectare ≈ 4 Bigha in Rajasthan
            area_sqm = round(area_hectares * 10000, 2)
            
            # Generate plot geometry
            center_lon, center_lat = village["center"]
            # Spread plots around village center
            plot_center = (
                center_lon + random.uniform(-0.02, 0.02),
                center_lat + random.uniform(-0.02, 0.02)
            )
            plot_coords = generate_plot_polygon(plot_center, area_sqm)
            centroid = calculate_centroid(plot_coords)
            
            # Land use
            land_use_hi, land_use_en = random.choice(LAND_USE_TYPES)
            
            # Random dates
            mutation_date = (datetime.now() - timedelta(days=random.randint(30, 3650))).strftime("%Y-%m-%d")
            last_updated = datetime.now().strftime("%Y-%m-%d")
            
            # Determine if this record should have mismatches
            has_mismatch = random.random() < mismatch_rate
            area_mismatch = False
            name_mismatch = False
            mismatch_details = ""
            
            # Store original values for mismatch creation
            original_area_sqm = area_sqm
            original_owner_en = owner_en
            
            if has_mismatch:
                mismatch_type = random.choice(["area", "name", "both"])
                
                if mismatch_type in ["area", "both"]:
                    # Area mismatch: 10-50% difference
                    variation = random.uniform(0.10, 0.50)
                    if random.random() < 0.5:
                        area_sqm = round(original_area_sqm * (1 + variation), 2)
                        mismatch_details += f"Area inflated by {variation*100:.1f}%. "
                    else:
                        area_sqm = round(original_area_sqm * (1 - variation), 2)
                        mismatch_details += f"Area reduced by {variation*100:.1f}%. "
                    area_mismatch = True
                
                if mismatch_type in ["name", "both"]:
                    # Name mismatch: spelling variation
                    name_variations = [
                        (owner_en, owner_en.replace("a", "aa")),
                        (owner_en, owner_en.replace("i", "ee")),
                        (owner_en, owner_en.replace("u", "oo")),
                        (owner_en, owner_en.upper()),
                        (owner_en, owner_en.split()[0] + " " + owner_en.split()[-1][:3] + "."),
                    ]
                    original_owner_en, owner_en = random.choice(name_variations)
                    mismatch_details += f"Name variation: '{original_owner_en}' vs '{owner_en}'. "
                    name_mismatch = True
            
            record = LandRecord(
                record_id=record_id,
                plot_id=plot_id,
                khasra_number=str(khasra_num),
                khata_number=str(khata_num),
                village_code=village["code"],
                village_name_en=village["name_en"],
                village_name_hi=village["name_hi"],
                tehsil=village["tehsil"],
                district=village["district"],
                state=village["state"],
                owner_name_hi=owner_hi,
                owner_name_en=owner_en,
                father_name_hi=father_hi,
                father_name_en=father_en,
                owner_address=f"{village['name_en']}, {village['tehsil']}, {village['district']}, {village['pin_code']}",
                area_hectares=area_hectares,
                area_bigha=area_bigha,
                area_sqm=area_sqm,
                plot_geometry_wkt=polygon_to_wkt(plot_coords),
                centroid_lon=centroid[0],
                centroid_lat=centroid[1],
                land_use_hi=land_use_hi,
                land_use_en=land_use_en,
                soil_type=random.choice(["Alluvial", "Sandy", "Clay", "Loamy", "Black Cotton"]),
                irrigation_source=random.choice(["Well", "Tubewell", "Canal", "Rainfed", "Tank"]),
                mutation_date=mutation_date,
                last_updated=last_updated,
                record_source="Revenue Department, Rajasthan",
                has_area_mismatch=area_mismatch,
                has_name_mismatch=name_mismatch,
                mismatch_details=mismatch_details.strip()
            )
            records.append(record)
            
            if record_count % 100 == 0:
                print(f"  Generated {record_count} records...")
    
    return records, village_boundaries


# ==========================================
# Export Functions
# ==========================================

def export_to_geojson(records: List[LandRecord], village_boundaries: List[Dict], output_dir: str):
    """Export land records and village boundaries to GeoJSON files."""
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Export plot boundaries
    plot_features = []
    for record in records:
        # Parse WKT to coordinates
        wkt = record.plot_geometry_wkt
        coords_str = wkt.replace("POLYGON((", "").replace("))", "")
        coords = [[float(x) for x in pair.split()] for pair in coords_str.split(", ")]
        
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [coords]
            },
            "properties": {
                "record_id": record.record_id,
                "plot_id": record.plot_id,
                "khasra_number": record.khasra_number,
                "khata_number": record.khata_number,
                "village_code": record.village_code,
                "village_name_en": record.village_name_en,
                "village_name_hi": record.village_name_hi,
                "owner_name_en": record.owner_name_en,
                "owner_name_hi": record.owner_name_hi,
                "area_hectares": record.area_hectares,
                "area_sqm": record.area_sqm,
                "land_use_en": record.land_use_en,
                "has_mismatch": record.has_area_mismatch or record.has_name_mismatch,
                "mismatch_details": record.mismatch_details if record.mismatch_details else None
            }
        }
        plot_features.append(feature)
    
    plots_geojson = {
        "type": "FeatureCollection",
        "name": "Amer Region Land Parcels",
        "crs": {"type": "name", "properties": {"name": "EPSG:4326"}},
        "features": plot_features
    }
    
    plots_path = os.path.join(output_dir, "plots.geojson")
    with open(plots_path, 'w', encoding='utf-8') as f:
        json.dump(plots_geojson, f, ensure_ascii=False, indent=2)
    print(f"  Exported {len(plot_features)} plots to {plots_path}")
    
    # 2. Export village boundaries
    village_features = []
    for vb in village_boundaries:
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [vb["boundary"]]
            },
            "properties": {
                "village_code": vb["code"],
                "village_name_en": vb["name_en"],
                "village_name_hi": vb["name_hi"],
                "tehsil": vb["tehsil"],
                "district": vb["district"]
            }
        }
        village_features.append(feature)
    
    villages_geojson = {
        "type": "FeatureCollection",
        "name": "Amer Region Village Boundaries",
        "crs": {"type": "name", "properties": {"name": "EPSG:4326"}},
        "features": village_features
    }
    
    villages_path = os.path.join(output_dir, "village_boundaries.geojson")
    with open(villages_path, 'w', encoding='utf-8') as f:
        json.dump(villages_geojson, f, ensure_ascii=False, indent=2)
    print(f"  Exported {len(village_features)} village boundaries to {villages_path}")


def export_to_csv(records: List[LandRecord], output_dir: str):
    """Export land records to CSV with deliberate mismatches flagged."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Main records CSV
    csv_path = os.path.join(output_dir, "land_records.csv")
    
    fieldnames = [
        "record_id", "plot_id", "khasra_number", "khata_number",
        "village_code", "village_name_en", "village_name_hi",
        "tehsil", "district", "state",
        "owner_name_en", "owner_name_hi", "father_name_en", "father_name_hi",
        "owner_address",
        "area_hectares", "area_bigha", "area_sqm",
        "centroid_lon", "centroid_lat",
        "land_use_en", "land_use_hi", "soil_type", "irrigation_source",
        "mutation_date", "last_updated", "record_source",
        "has_area_mismatch", "has_name_mismatch", "mismatch_details"
    ]
    
    with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for record in records:
            row = {
                "record_id": record.record_id,
                "plot_id": record.plot_id,
                "khasra_number": record.khasra_number,
                "khata_number": record.khata_number,
                "village_code": record.village_code,
                "village_name_en": record.village_name_en,
                "village_name_hi": record.village_name_hi,
                "tehsil": record.tehsil,
                "district": record.district,
                "state": record.state,
                "owner_name_en": record.owner_name_en,
                "owner_name_hi": record.owner_name_hi,
                "father_name_en": record.father_name_en,
                "father_name_hi": record.father_name_hi,
                "owner_address": record.owner_address,
                "area_hectares": record.area_hectares,
                "area_bigha": record.area_bigha,
                "area_sqm": record.area_sqm,
                "centroid_lon": record.centroid_lon,
                "centroid_lat": record.centroid_lat,
                "land_use_en": record.land_use_en,
                "land_use_hi": record.land_use_hi,
                "soil_type": record.soil_type,
                "irrigation_source": record.irrigation_source,
                "mutation_date": record.mutation_date,
                "last_updated": record.last_updated,
                "record_source": record.record_source,
                "has_area_mismatch": record.has_area_mismatch,
                "has_name_mismatch": record.has_name_mismatch,
                "mismatch_details": record.mismatch_details
            }
            writer.writerow(row)
    
    print(f"  Exported {len(records)} records to {csv_path}")
    
    # Summary CSV
    summary_path = os.path.join(output_dir, "summary_by_village.csv")
    
    village_stats = {}
    for record in records:
        code = record.village_code
        if code not in village_stats:
            village_stats[code] = {
                "village_name_en": record.village_name_en,
                "village_name_hi": record.village_name_hi,
                "total_records": 0,
                "total_area_hectares": 0,
                "mismatched_records": 0
            }
        village_stats[code]["total_records"] += 1
        village_stats[code]["total_area_hectares"] += record.area_hectares
        if record.has_area_mismatch or record.has_name_mismatch:
            village_stats[code]["mismatched_records"] += 1
    
    with open(summary_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["village_code", "village_name_en", "village_name_hi", 
                        "total_records", "total_area_hectares", "mismatched_records", "mismatch_percentage"])
        
        for code, stats in village_stats.items():
            mismatch_pct = round(stats["mismatched_records"] / stats["total_records"] * 100, 1)
            writer.writerow([
                code,
                stats["village_name_en"],
                stats["village_name_hi"],
                stats["total_records"],
                round(stats["total_area_hectares"], 2),
                stats["mismatched_records"],
                f"{mismatch_pct}%"
            ])
    
    print(f"  Exported summary to {summary_path}")


# ==========================================
# Main Entry Point
# ==========================================

def main():
    """Generate all data files."""
    print("=" * 60)
    print("Amer Region Land Record Data Generator")
    print("=" * 60)
    print(f"\nVillages: {', '.join([v['name_en'] for v in VILLAGES])}")
    print(f"Output directory: {OUTPUT_DIR}\n")
    
    # Generate records
    print("[1/3] Generating land records...")
    records, village_boundaries = generate_land_records(
        num_records=550,  # Generate 550 to ensure we have plenty
        mismatch_rate=0.15  # 15% records with mismatches
    )
    
    # Count mismatches
    mismatches = sum(1 for r in records if r.has_area_mismatch or r.has_name_mismatch)
    print(f"  Total records: {len(records)}")
    print(f"  Records with mismatches: {mismatches} ({mismatches/len(records)*100:.1f}%)")
    
    # Export to GeoJSON
    print("\n[2/3] Exporting to GeoJSON...")
    export_to_geojson(records, village_boundaries, OUTPUT_DIR)
    
    # Export to CSV
    print("\n[3/3] Exporting to CSV...")
    export_to_csv(records, OUTPUT_DIR)
    
    print("\n" + "=" * 60)
    print("Data generation complete!")
    print("=" * 60)
    print(f"\nOutput files:")
    print(f"  - {os.path.join(OUTPUT_DIR, 'plots.geojson')}")
    print(f"  - {os.path.join(OUTPUT_DIR, 'village_boundaries.geojson')}")
    print(f"  - {os.path.join(OUTPUT_DIR, 'land_records.csv')}")
    print(f"  - {os.path.join(OUTPUT_DIR, 'summary_by_village.csv')}")


if __name__ == "__main__":
    main()
