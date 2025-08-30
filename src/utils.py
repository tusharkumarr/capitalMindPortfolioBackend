# Helper functions can go here
def save_parquet(df, file_path):
    df.to_parquet(file_path, index=False)
