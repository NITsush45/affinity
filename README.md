# Data Extraction Assignment Portfolio

This repository contains three data extraction tasks covering **web scraping**, **SQL queries**, and **shell scripting**:

1. **OLX Car Cover Scraper** – Python program to fetch car cover listings from OLX India.  
2. **Rfam MySQL Queries** – Python program interacting with the public Rfam MySQL database.  
3. **AMFI NAV Extractor** – Bash script to extract mutual fund NAV data from AMFI India.

---

## 1️⃣ OLX Car Cover Scraper

**Script:** `olx_car_cover_scraper.py`  
**Purpose:** Scrapes car cover listings from OLX India and prints **Title**, **Description**, and **Price** in a tabular format.

### 🖼 Results Screenshot
![OLX Car Cover Listings](screenshot/olx_screenshot.png)

### 🛠 Requirements

- Python **3.8+**
- Packages:
```bash
pip install requests beautifulsoup4 pandas tabulate
 
▶️ How to Run
python olx.py

📊 Output

Tabular format with columns: Title, Description, Price

Sample summary printed: total listings and price range.


2️⃣ Rfam MySQL Queries

Script: rfam_queries.py
Purpose: Connects to the public Rfam MySQL database hosted by EMBL-EBI to answer taxonomy and DNA sequence queries.

### 🖼 Results Screenshot
![rfam result](screenshot/result.png)

📌 Database Details

Host: mysql-rfam-public.ebi.ac.uk

Port: 4497

Username: rfamro

Database: Rfam

Access: Read-only

🛠 Requirements
pip install mysql-connector-python

▶️ How to Run
python rfam_queries.py

📊 Questions Addressed

Q2a – Tiger Taxonomy

Count distinct tiger species in the taxonomy table.

Retrieve the ncbi_id of the Sumatran Tiger.

Q2b – Table Relationships

Identify all columns that can be used to connect tables in the database.

Q2c – Rice DNA Sequences

Find the rice species with the longest DNA sequence.

Q2d – Paginated Large Families

List families with DNA sequences >1,000,000 bases.

Return the 9th page with 15 results per page (family accession ID, family name, max DNA length).

📤 Output

Results printed in console.

Large result sets truncated for readability.

3️⃣ AMFI NAV Extractor

Script: amfi_nav.sh
Purpose: Downloads NAV data from AMFI India and saves Scheme Name and Asset Value in TSV and JSON formats.

🖼 Results Screenshot
scre

🛠 Requirements

Bash (Git Bash or WSL on Windows)

curl and awk

▶️ How to Run
bash amfi_nav.sh

📊 Output

scheme_nav_data.tsv → Tab-separated file (Scheme Name, Asset Value)

scheme_nav_data.json → JSON array of schemes

The script prints a note explaining why TSV is adequate for tabular data and when JSON is preferred.