from kaggle.api.kaggle_api_extended import KaggleApi
import os


class KaggleTools:
    def __init__(self):
        """Initialize Kaggle API"""
        self.api = KaggleApi()
        self.api.authenticate()
    
    def search_datasets(self, query: str, max_results: int = 5) -> list:
        """
        Search for datasets on Kaggle
        
        Args:
            query: Search term (e.g., "titanic", "housing prices")
            max_results: Maximum number of results to return
        
        Returns:
            List of dataset information
        """
        try:
            datasets = self.api.dataset_list(search=query, page=1)
            datasets = list(datasets)[:max_results]
            
            results = []
            for i, dataset in enumerate(datasets, 1):
                results.append({
                    "number": i,
                    "ref": dataset.ref,
                    "title": dataset.title
                })
            
            return results
            
        except Exception as e:
            return [{"error": f"Search failed: {str(e)}"}]
    
    def download_dataset(self, dataset_ref: str, download_path: str = "./data") -> dict:
        """
        Download a dataset from Kaggle
        
        Args:
            dataset_ref: Dataset reference (e.g., "username/dataset-name")
            download_path: Where to save the dataset
        
        Returns:
            Dictionary with download status and file path
        """
        try:
            os.makedirs(download_path, exist_ok=True)
            
            self.api.dataset_download_files(
                dataset_ref, 
                path=download_path, 
                unzip=True
            )
            
            files = os.listdir(download_path)
            csv_files = [f for f in files if f.endswith('.csv')]
            
            return {
                "status": "success",
                "message": f"Downloaded dataset: {dataset_ref}",
                "path": download_path,
                "files": files,
                "csv_files": csv_files
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Download failed: {str(e)}"
            }
