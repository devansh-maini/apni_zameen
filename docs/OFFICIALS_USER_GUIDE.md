# अधिकारी मार्गदर्शिका | Officials User Guide
## Apni Zameen - भू-अभिलेख डिजिटलीकरण प्रणाली

---

## परिचय | Introduction

Apni Zameen एक भू-अभिलेख डिजिटलीकरण प्रणाली है जो मानचित्र डेटा और राजस्व रिकॉर्ड के बीच विसंगतियों का पता लगाती है।

This system links spatial land parcel maps with textual ownership records to automatically detect and help resolve discrepancies.

---

## Quick Start

### 1. Accessing the System
- **URL:** http://localhost:3000 (Frontend)
- **API:** http://localhost:8000/docs (API Documentation)

### 2. Login (Future Feature)
Currently public access. Production will require:
- Username: Your official email
- Password: Assigned by admin

---

## मुख्य कार्य | Key Functions

### A. नक्शा देखना | Viewing the Map

1. Open the Map View from the navigation menu
2. Select your **village** from the dropdown
3. Click on any plot to see details

**Color Coding:**
- 🟢 **Green** - No discrepancies, records match
- 🟡 **Yellow** - Minor issues (name spelling, <5% area difference)
- 🟠 **Orange** - Major issues (5-25% area difference)
- 🔴 **Red** - Critical issues (>25% area difference, boundary problems)

---

### B. विसंगति विवरण | Discrepancy Details

When you click a plot, you'll see:

| Field | Description |
|-------|-------------|
| **Plot ID** | खसरा संख्या - Unique plot identifier |
| **Owner Name** | स्वामी का नाम (Hindi & English) |
| **Computed Area** | मानचित्र क्षेत्रफल - From map/survey |
| **Recorded Area** | दर्ज क्षेत्रफल - From revenue records |
| **Area Difference** | विसंगति प्रतिशत |
| **Discrepancy Type** | AREA_MISMATCH / NAME_MISMATCH |

---

### C. नकल डाउनलोड | Downloading Nakal

To get the official land record copy (Nakal):

1. Click on a plot on the map
2. View the plot details panel
3. Click **📄 Download Nakal** button
4. PDF will download with:
   - Plot details (खसरा/खाता)
   - Owner information
   - Area comparison (map vs record)
   - Discrepancy status

---

### D. विसंगति समाधान | Resolving Discrepancies

#### For Patwari / RI:
1. Go to **Discrepancies** page
2. Filter by your village
3. Click on a discrepancy to view details
4. After field verification, update status:
   - **In Progress** - Investigation ongoing
   - **Resolved** - Issue fixed in records
   - **Rejected** - False positive

#### Resolution Steps:
```
1. Field Verification
   ↓
2. Document Collection
   ↓
3. Measurement (if needed)
   ↓
4. Update in Bhulekh
   ↓
5. Mark Resolved in System
```

---

### E. रिपोर्ट निर्यात | Exporting Reports

1. Go to **Reports** section
2. Select report type:
   - Village Summary
   - Discrepancy List
   - Resolution Progress
3. Choose format: PDF or Excel
4. Click **Export**

---

## विसंगति प्रकार | Discrepancy Types

### 1. क्षेत्रफल विसंगति | Area Mismatch
**Cause:** Map computed area ≠ Revenue record area

**Resolution Flow:**
1. Verify boundaries on ground
2. Check for encroachment/illegal possession
3. If map correct → Update revenue records
4. If records correct → Update map data

### 2. नाम विसंगति | Name Mismatch
**Cause:** Spelling differences, abbreviations, transliteration errors

**Resolution Flow:**
1. Verify with ID documents (Aadhaar, Voter ID)
2. Check mutation records
3. Update the incorrect record

### 3. सीमा विसंगति | Boundary Mismatch
**Cause:** Overlapping plots, missing boundaries

**Resolution Flow:**
1. Joint survey with adjacent landowners
2. Demarcation by survey team
3. Update both map and records

---

## अक्सर पूछे जाने वाले प्रश्न | FAQ

**Q: मुझे "Area inflated by 39%" संदेश दिखाई देता है। इसका क्या मतलब है?**

A: इसका मतलब है कि मानचित्र में प्लॉट का क्षेत्रफल राजस्व रिकॉर्ड से 39% अधिक है। यह अवैध कब्जा या माप त्रुटि हो सकती है।

---

**Q: How do I search for a specific plot?**

A: Use the search bar at the top. You can search by:
- Plot ID (e.g., 305001/143/8)
- Owner name (Hindi or English)

---

**Q: क्या मैं बिना इंटरनेट के सिस्टम का उपयोग कर सकता हूं?**

A: नहीं, इस समय इंटरनेट कनेक्शन आवश्यक है। भविष्य में ऑफलाइन मोड आ सकता है।

---

**Q: Who can modify discrepancy status?**

A: Only authorized officials (Patwari, RI, Tehsildar) with login credentials can modify records.

---

## संपर्क | Support

| Issue Type | Contact |
|------------|---------|
| Technical | apnizameen-support@rajasthan.gov.in |
| Training | Your district IT officer |
| Policy | Revenue Department HQ |

---

## शॉर्टकट | Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Ctrl + F` | Search plots |
| `Esc` | Close popup |
| `+` / `-` | Zoom map |
| `Arrow keys` | Pan map |

---

*Document Version: 1.0*  
*Last Updated: February 2026*
