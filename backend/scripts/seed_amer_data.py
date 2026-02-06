"""
Seed the Amer region land record data into the database.
Reads from the generated CSV and GeoJSON files.
"""
import sys
import os
import csv
import json
import uuid
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import Parcel, LandRecord, Discrepancy


DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "amer_region")


def clear_existing_data(db):
    """Clear existing Amer region data before seeding."""
    print("  Clearing existing data...")
    
    # Get village codes for Amer region
    amer_village_codes = ["305001", "305002", "305003", "305004", "305005"]
    
    # Delete discrepancies first (foreign key constraint)
    deleted_discrepancies = db.query(Discrepancy).filter(
        Discrepancy.plot_id.like("305%")
    ).delete(synchronize_session=False)
    
    # Delete land records
    deleted_records = db.query(LandRecord).filter(
        LandRecord.plot_id.like("305%")
    ).delete(synchronize_session=False)
    
    # Delete parcels
    deleted_parcels = db.query(Parcel).filter(
        Parcel.village_code.in_(amer_village_codes)
    ).delete(synchronize_session=False)
    
    db.commit()
    print(f"    Deleted {deleted_discrepancies} discrepancies, {deleted_records} records, {deleted_parcels} parcels")


def seed_from_csv(db):
    """Seed parcels and land records from CSV file."""
    csv_path = os.path.join(DATA_DIR, "land_records.csv")
    
    if not os.path.exists(csv_path):
        print(f"  ERROR: CSV file not found: {csv_path}")
        print("  Run 'python scripts/generate_amer_data.py' first!")
        return 0, 0
    
    parcels_created = 0
    records_created = 0
    
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            # Create Parcel
            parcel_id = uuid.uuid4()
            
            # Build WKT geometry from centroid (simplified - actual geometry is in GeoJSON)
            # For full geometry, we'll read from GeoJSON
            centroid_wkt = f"POINT({row['centroid_lon']} {row['centroid_lat']})"
            
            # area_sqm is the COMPUTED area (from map/survey - may have mismatch)
            computed_area = float(row['area_sqm'])
            
            # area_hectares * 10000 is the RECORDED area (from official records)
            recorded_area = float(row['area_hectares']) * 10000
            
            parcel = Parcel(
                id=parcel_id,
                plot_id=row['plot_id'],
                village_code=row['village_code'],
                village_name=row['village_name_hi'],
                geometry=centroid_wkt,  # Will be updated from GeoJSON
                centroid=centroid_wkt,
                computed_area_sqm=computed_area  # From map/survey
            )
            db.add(parcel)
            parcels_created += 1
            
            # Create LandRecord with RECORDED area (from official documents)
            record = LandRecord(
                id=uuid.uuid4(),
                plot_id=row['plot_id'],
                parcel_id=parcel_id,
                owner_name_hindi=row['owner_name_hi'],
                owner_name_english=row['owner_name_en'],
                father_name_hindi=row['father_name_hi'],
                father_name_english=row['father_name_en'],
                recorded_area_sqm=recorded_area,  # Official recorded area
                recorded_area_text=f"{row['area_hectares']} हेक्टेयर",
                record_type="खतौनी",
                khata_number=row['khata_number'],
                khatauni_number=row['khasra_number'],
                version=1,
                is_current=True
            )
            db.add(record)
            records_created += 1
            
            # Commit in batches for performance
            if parcels_created % 100 == 0:
                db.commit()
                print(f"    Processed {parcels_created} records...")
    
    db.commit()
    return parcels_created, records_created


def update_geometries_from_geojson(db):
    """Update parcel geometries from the plots GeoJSON file."""
    geojson_path = os.path.join(DATA_DIR, "plots.geojson")
    
    if not os.path.exists(geojson_path):
        print(f"  WARNING: GeoJSON file not found: {geojson_path}")
        return 0
    
    with open(geojson_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    updated = 0
    for feature in data.get("features", []):
        plot_id = feature["properties"]["plot_id"]
        geometry = feature["geometry"]
        
        # Convert GeoJSON geometry to WKT
        if geometry["type"] == "Polygon":
            coords = geometry["coordinates"][0]
            coord_str = ", ".join([f"{c[0]} {c[1]}" for c in coords])
            wkt = f"POLYGON(({coord_str}))"
            
            # Update parcel
            parcel = db.query(Parcel).filter(Parcel.plot_id == plot_id).first()
            if parcel:
                parcel.geometry = wkt
                updated += 1
    
    db.commit()
    return updated


def create_discrepancies(db):
    """Create discrepancy records for records with mismatches."""
    from app.models.discrepancy import DiscrepancyType, Severity, DiscrepancyStatus
    
    csv_path = os.path.join(DATA_DIR, "land_records.csv")
    
    if not os.path.exists(csv_path):
        return 0
    
    discrepancies_created = 0
    
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            has_area_mismatch = row.get('has_area_mismatch', '').lower() == 'true'
            has_name_mismatch = row.get('has_name_mismatch', '').lower() == 'true'
            
            if has_area_mismatch or has_name_mismatch:
                # Get the parcel
                parcel = db.query(Parcel).filter(Parcel.plot_id == row['plot_id']).first()
                land_record = db.query(LandRecord).filter(LandRecord.plot_id == row['plot_id']).first()
                
                if parcel and land_record:
                    # Determine discrepancy type (use enum)
                    if has_area_mismatch:
                        disc_type = DiscrepancyType.AREA_MISMATCH
                        severity = Severity.MAJOR
                    else:
                        disc_type = DiscrepancyType.NAME_MISMATCH
                        severity = Severity.MINOR
                    
                    discrepancy = Discrepancy(
                        id=uuid.uuid4(),
                        plot_id=row['plot_id'],
                        village_code=row['village_code'],
                        parcel_id=parcel.id,
                        record_id=land_record.id,
                        discrepancy_type=disc_type,
                        severity=severity,
                        explanation=row.get('mismatch_details', 'Data mismatch detected'),
                        status=DiscrepancyStatus.OPEN
                    )
                    db.add(discrepancy)
                    discrepancies_created += 1
    
    db.commit()
    return discrepancies_created


def main():
    """Main seeding function."""
    print("=" * 60)
    print("Seeding Amer Region Data into Database")
    print("=" * 60)
    
    db = SessionLocal()
    
    try:
        # Step 1: Clear existing Amer data
        print("\n[1/4] Clearing existing Amer region data...")
        clear_existing_data(db)
        
        # Step 2: Seed from CSV
        print("\n[2/4] Seeding parcels and land records from CSV...")
        parcels, records = seed_from_csv(db)
        print(f"    Created {parcels} parcels and {records} land records")
        
        # Step 3: Update geometries from GeoJSON
        print("\n[3/4] Updating plot geometries from GeoJSON...")
        updated = update_geometries_from_geojson(db)
        print(f"    Updated {updated} parcel geometries")
        
        # Step 4: Create discrepancies
        print("\n[4/4] Creating discrepancy records...")
        discrepancies = create_discrepancies(db)
        print(f"    Created {discrepancies} discrepancy records")
        
        print("\n" + "=" * 60)
        print("Seeding complete!")
        print("=" * 60)
        print(f"\nSummary:")
        print(f"  - Parcels: {parcels}")
        print(f"  - Land Records: {records}")
        print(f"  - Discrepancies: {discrepancies}")
        
    except Exception as e:
        db.rollback()
        print(f"\nERROR: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
