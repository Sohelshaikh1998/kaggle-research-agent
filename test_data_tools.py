from tools.data_tools import DataCleaningTools

# Initialize
cleaner = DataCleaningTools()

# Test with the Iris dataset we downloaded
print("📂 Loading Iris dataset...\n")
load_result = cleaner.load_csv("./data/Iris.csv")
print(f"Status: {load_result['status']}")
print(f"Rows: {load_result.get('rows', 0)}")
print(f"Columns: {load_result.get('columns', 0)}\n")

# Analyze the data
print("🔍 Analyzing data quality...\n")
analysis = cleaner.analyze_data()
if analysis['status'] == 'success':
    print(f"Missing values: {analysis['analysis']['missing_values']}")
    print(f"Duplicates: {analysis['analysis']['duplicates']}\n")

# Clean the data
print("🧹 Cleaning data...\n")
clean_result = cleaner.clean_data()
print(f"Status: {clean_result['status']}")
print(f"Duplicates removed: {clean_result.get('duplicates_removed', 0)}\n")

# Export to Excel
print("📤 Exporting to Excel...\n")
export_result = cleaner.export_to_excel()
print(f"Status: {export_result['status']}")
print(f"File saved: {export_result.get('file_path', 'N/A')}")
