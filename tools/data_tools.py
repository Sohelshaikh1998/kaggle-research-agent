import pandas as pd
import os


class DataCleaningTools:
    def __init__(self):
        """Initialize data cleaning tools"""
        self.df = None
        self.original_shape = None
        self.dataset_name = None   # important


    # ================================
    # LOAD CSV
    # ================================
    def load_csv(self, file_path: str) -> dict:
        """
        Load a CSV file into pandas DataFrame
        """
        try:
            self.df = pd.read_csv(file_path)
            self.original_shape = self.df.shape

            # Extract dataset name from file
            self.dataset_name = os.path.splitext(
                os.path.basename(file_path)
            )[0]

            return {
                "status": "success",
                "message": f"Loaded CSV: {file_path}",
                "rows": self.df.shape[0],
                "columns": self.df.shape[1],
                "column_names": list(self.df.columns),
            }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to load CSV: {str(e)}"
            }


    # ================================
    # ANALYZE DATA
    # ================================
    def analyze_data(self) -> dict:
        """
        Analyze the loaded data for quality issues
        """
        if self.df is None:
            return {"status": "error", "message": "No data loaded"}

        try:
            analysis = {
                "total_rows": len(self.df),
                "total_columns": len(self.df.columns),
                "missing_values": self.df.isnull().sum().to_dict(),
                "duplicates": int(self.df.duplicated().sum()),
                "data_types": self.df.dtypes.astype(str).to_dict(),
            }

            return {
                "status": "success",
                "analysis": analysis
            }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Analysis failed: {str(e)}"
            }


    # ================================
    # CLEAN DATA
    # ================================
    def clean_data(self) -> dict:
        """
        Clean data by removing duplicates and handling missing values
        """
        if self.df is None:
            return {"status": "error", "message": "No data loaded"}

        try:
            original_rows = len(self.df)

            # Remove duplicates
            duplicates_before = int(self.df.duplicated().sum())
            self.df = self.df.drop_duplicates()

            # Handle numeric columns
            numeric_cols = self.df.select_dtypes(include=["number"]).columns
            for col in numeric_cols:
                if self.df[col].isnull().any():
                    self.df[col] = self.df[col].fillna(
                        self.df[col].median()
                    )

            # Handle categorical columns
            categorical_cols = self.df.select_dtypes(exclude=["number"]).columns
            for col in categorical_cols:
                if self.df[col].isnull().any():
                    mode = self.df[col].mode()
                    fill_value = mode[0] if not mode.empty else "Unknown"
                    self.df[col] = self.df[col].fillna(fill_value)

            cleaned_rows = len(self.df)

            return {
                "status": "success",
                "message": "Data cleaned successfully",
                "original_rows": original_rows,
                "cleaned_rows": cleaned_rows,
                "duplicates_removed": duplicates_before,
                "rows_removed": original_rows - cleaned_rows,
            }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Cleaning failed: {str(e)}"
            }


    # ================================
    # EXPORT TO EXCEL
    # ================================
    def export_to_excel(self) -> dict:
        """
        Export cleaned data to a uniquely named Excel file
        """
        if self.df is None:
            return {"status": "error", "message": "No data to export"}

        if not self.dataset_name:
            return {"status": "error", "message": "Dataset name missing"}

        try:
            os.makedirs("./data", exist_ok=True)

            output_path = f"./data/{self.dataset_name}_cleaned.xlsx"

            self.df.to_excel(
                output_path,
                index=False,
                engine="openpyxl"
            )

            return {
                "status": "success",
                "message": "Data exported successfully",
                "file_path": output_path,
                "rows_exported": len(self.df),
                "columns_exported": len(self.df.columns),
            }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Export failed: {str(e)}"
            }


    # ================================
    # DATA SUMMARY FOR RESEARCH REPORT
    # ================================
    def generate_data_summary(self) -> dict:
        """
        Generate structured statistics for research report
        """
        if self.df is None:
            return {"status": "error", "message": "No data loaded"}

        try:
            summary = {
                "rows": len(self.df),
                "columns": list(self.df.columns),
                "missing_percentage": (
                    self.df.isnull().sum() / len(self.df) * 100
                ).round(2).to_dict(),
                "top_values": {}
            }

            # Top categorical values
            categorical_cols = self.df.select_dtypes(exclude=["number"]).columns
            for col in categorical_cols:
                summary["top_values"][col] = (
                    self.df[col].value_counts().head(3).to_dict()
                )

            return {
                "status": "success",
                "summary": summary
            }

        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
