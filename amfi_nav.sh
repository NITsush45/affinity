#!/bin/bash
# Extracts Scheme Name and Asset Value from AMFI India NAV data

URL="https://www.amfiindia.com/spages/NAVAll.txt"
TSV_FILE="scheme_nav_data.tsv"
JSON_FILE="scheme_nav_data.json"

echo "Downloading data from AMFI India..."
curl -s "$URL" -o nav_data.txt

echo "Processing data..."
echo -e "Scheme Name\tAsset Value" > "$TSV_FILE"

# Process each line, extract Scheme Name (4th field) and Asset Value (5th field)
awk -F';' 'NR>1 {print $4 "\t" $5}' nav_data.txt >> "$TSV_FILE"

echo "TSV file created: $TSV_FILE"
echo "Total records extracted: $(($(wc -l < "$TSV_FILE") - 1))"

# Create JSON format (optional)
echo "Creating JSON format..."
echo "[" > "$JSON_FILE"
awk -F';' 'NR>1 {
    if(NR>2) printf ",\n"
    printf "  {\n"
    printf "    \"scheme_name\": \"%s\",\n", $4
    printf "    \"asset_value\": \"%s\"\n", $5
    printf "  }"
}' nav_data.txt >> "$JSON_FILE"
echo -e "\n]" >> "$JSON_FILE"

echo "JSON file created: $JSON_FILE"

# Cleanup
rm nav_data.txt

echo "Extraction complete!"
echo ""
echo "Note on JSON format:"
echo "===================="
echo "While TSV is suitable for this tabular data, JSON would be better for:"
echo "1. Hierarchical data (fund categories, sub-categories)"
echo "2. Multiple data types (numbers, strings, arrays)"
echo "3. API responses"
echo "4. Web applications"
echo "5. When metadata needs to be included with each record"
echo ""
echo "For this specific NAV data, TSV is efficient and adequate since:"
echo "- Data is flat/tabular"
echo "- Files are large (daily updates)"
echo "- Simple columnar structure"
echo "- Easy to import into spreadsheets"