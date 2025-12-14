from tools.kaggle_tools import KaggleTools

# Initialize
kaggle = KaggleTools()

# Test 1: Search for datasets
print("🔍 Searching for 'titanic' datasets...\n")
results = kaggle.search_datasets("titanic", max_results=3)

print(f"Number of results: {len(results)}")

for dataset in results:
    if "error" in dataset:
        print(f"❌ Error: {dataset['error']}")
    else:
        print(f"{dataset['number']}. {dataset['title']}")
        print(f"   Ref: {dataset['ref']}\n")

# Test 2: Download iris dataset
print("\n📥 Downloading 'uciml/iris' dataset...\n")
download_result = kaggle.download_dataset('uciml/iris')
print(f"Status: {download_result['status']}")
print(f"Message: {download_result['message']}")
if download_result['status'] == 'success':
    print(f"CSV Files: {download_result.get('csv_files', [])}")
