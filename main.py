from utils.scraper import scrape_tweets
from utils.processor import clean_data, save_to_parquet
from utils.analysis import text_to_signal, aggregate_signals, plot_signals

if __name__ == "__main__":
    # Step 1: Scrape tweets
    tweets_df = scrape_tweets(
        hashtags=["#nifty50", "#sensex", "#intraday", "#banknifty"],
        limit=2000
    )

    # Step 2: Clean and normalize
    tweets_df = clean_data(tweets_df)

    # Step 3: Save raw data to Parquet
    save_to_parquet(tweets_df, "data/tweets.parquet")

    # Step 4: Convert text to numerical signals
    features = text_to_signal(tweets_df['content'])

    # Step 5: Aggregate signals
    aggregated = aggregate_signals(features)

    # Step 6: Plot results
    plot_signals(aggregated)
