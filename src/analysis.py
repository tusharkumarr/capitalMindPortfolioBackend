import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

def text_to_signal(file_path="../data/tweets.parquet"):
    df = pd.read_parquet(file_path)
    
    # Convert tweets to TF-IDF vectors
    tfidf = TfidfVectorizer(max_features=500)
    X = tfidf.fit_transform(df["content"])
    
    print("Sample TF-IDF features shape:", X.shape)
    return X

if __name__ == "__main__":
    text_to_signal()
