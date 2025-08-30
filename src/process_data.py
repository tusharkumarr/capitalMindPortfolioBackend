import pandas as pd

def clean_tweets(file_path="../data/tweets.parquet"):
    df = pd.read_parquet(file_path)
    
    # Basic cleaning
    df["content"] = df["content"].str.replace(r"\s+", " ", regex=True)
    df["content"] = df["content"].str.strip()
    
    # Deduplicate again
    df.drop_duplicates(subset=["content", "timestamp"], inplace=True)
    
    df.to_parquet(file_path, index=False)
    print(f"Cleaned and deduplicated {len(df)} tweets")
    
if __name__ == "__main__":
    clean_tweets()
