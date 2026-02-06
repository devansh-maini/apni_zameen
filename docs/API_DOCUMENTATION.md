# Apni Zameen - API Documentation & Data Schema

## Base URL
```
http://localhost:8000/api
```

---

## Authentication
All endpoints are currently public. In production, add JWT token in Authorization header:
```
Authorization: Bearer <token>
```

---

## Endpoints

### 1. Parcels

#### GET /parcels/geojson
Returns parcel data in GeoJSON format.

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| village | string | Filter by village code (e.g., "305001") |
| limit | int | Max records to return (default: 100) |
| offset | int | Pagination offset |

**Response Schema:**
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Polygon",
        "coordinates": [[[lon, lat], ...]]
      },
      "properties": {
        "plot_id": "305001/143/8",
        "village_code": "305001",
        "village_name": "आमेर",
        "computed_area_sqm": 62387.41,
        "recorded_area_sqm": 44873.67,
        "area_difference_sqm": 17513.74,
        "owner_name_hi": "अजय मीणा",
        "owner_name_en": "Ajay Meena",
        "father_name_hi": "रामेश्वर मीणा",
        "father_name_en": "Rameshwar Meena",
        "khata_number": "143",
        "khasra_number": "8",
        "has_discrepancy": true,
        "discrepancy_type": "AREA_MISMATCH",
        "discrepancy_severity": "major",
        "discrepancy_status": "open",
        "discrepancy_explanation": "Area inflated by 39.0%"
      }
    }
  ]
}
```

---

### 2. Discrepancies

#### GET /discrepancies
List all discrepancies with filtering.

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| village | string | Filter by village code |
| severity | string | Filter: "major", "minor", "critical" |
| status | string | Filter: "open", "in_progress", "resolved" |
| limit | int | Max records (default: 100) |
| offset | int | Pagination offset |

**Response Schema:**
```json
{
  "discrepancies": [
    {
      "id": "uuid",
      "plot_id": "305001/143/8",
      "village_code": "305001",
      "discrepancy_type": "AREA_MISMATCH",
      "severity": "major",
      "status": "open",
      "explanation": "Area inflated by 39.0%",
      "created_at": "2026-02-06T19:26:26Z"
    }
  ],
  "total": 84,
  "page": 1,
  "limit": 100
}
```

#### PATCH /discrepancies/{id}
Update discrepancy status.

**Request Body:**
```json
{
  "status": "resolved",
  "resolution_remarks": "Corrected in revenue records"
}
```

---

### 3. Nakal (Land Record PDF)

#### GET /nakal/{plot_id}
Download PDF Nakal document for a plot.

**Path Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| plot_id | string | Plot ID (URL encoded, e.g., "305001%2F143%2F8") |

**Response:** PDF file (application/pdf)

#### GET /nakal/preview/{plot_id}
Preview PDF in browser (inline display).

---

### 4. Search

#### GET /search
Search plots by owner name or plot ID.

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| q | string | Search query (Hindi or English) |
| type | string | "owner" or "plot_id" |

---

### 5. Villages

#### GET /villages
List all villages in the system.

**Response:**
```json
{
  "villages": [
    {"code": "305001", "name": "आमेर"},
    {"code": "305002", "name": "जमवारामगढ़"}
  ]
}
```

---

## Data Schema

### Parcel Table
| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| plot_id | string | Unique plot identifier |
| village_code | string | Village code |
| village_name | string | Village name (Hindi) |
| geometry | Geometry | Polygon coordinates |
| computed_area_sqm | float | Area from map survey |
| created_at | datetime | Record creation time |

### LandRecord Table
| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| plot_id | string | Foreign key to parcel |
| owner_name_hindi | string | Owner name in Hindi |
| owner_name_english | string | Owner name in English |
| father_name_hindi | string | Father's name (Hindi) |
| father_name_english | string | Father's name (English) |
| recorded_area_sqm | float | Official record area |
| khata_number | string | Khata number |
| khatauni_number | string | Khasra/Khatauni number |
| is_current | boolean | Current version flag |

### Discrepancy Table
| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| plot_id | string | Related plot ID |
| discrepancy_type | enum | AREA_MISMATCH, NAME_MISMATCH, BOUNDARY_MISMATCH |
| severity | enum | MINOR, MAJOR, CRITICAL |
| status | enum | OPEN, IN_PROGRESS, RESOLVED, REJECTED |
| explanation | string | Description of discrepancy |
| resolved_at | datetime | Resolution timestamp |

---

## Error Responses
```json
{
  "error": "Not found",
  "detail": "Plot 305001/999/1 not found"
}
```

HTTP Status Codes:
- 200: Success
- 400: Bad request
- 404: Not found
- 500: Server error
