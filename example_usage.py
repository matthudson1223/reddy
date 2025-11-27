#!/usr/bin/env python3
"""
Example usage of the Reddit Scraper

This script demonstrates how to use the RedditScraper class programmatically.
"""

from reddit_scraper import RedditScraper


def example_basic_scrape():
    """Example: Basic scraping with default settings."""
    print("Example 1: Basic scraping of r/python")
    print("-" * 50)

    scraper = RedditScraper(config_path="config.ini")
    scraper.scrape_subreddit(
        subreddit_name="python",
        limit=10,  # Small limit for testing
        time_filter='week',
        sort='top'
    )

    scraper.export_to_json()
    scraper.export_to_csv()

    print(f"\n✓ Scraped {len(scraper.posts_data)} posts")
    print(f"✓ Scraped {len(scraper.comments_data)} comments")


def example_hot_posts():
    """Example: Scraping hot posts."""
    print("\n\nExample 2: Scraping hot posts from r/programming")
    print("-" * 50)

    scraper = RedditScraper(config_path="config.ini")
    scraper.scrape_subreddit(
        subreddit_name="programming",
        limit=5,
        sort='hot'
    )

    scraper.export_to_json()

    print(f"\n✓ Scraped {len(scraper.posts_data)} posts")
    print(f"✓ Scraped {len(scraper.comments_data)} comments")


def example_custom_output():
    """Example: Using custom output directory."""
    print("\n\nExample 3: Custom output directory")
    print("-" * 50)

    scraper = RedditScraper(config_path="config.ini")
    scraper.scrape_subreddit(
        subreddit_name="learnpython",
        limit=5,
        time_filter='day',
        sort='top'
    )

    # Export to custom directory
    scraper.export_to_json(output_dir="my_custom_output")
    scraper.export_to_csv(output_dir="my_custom_output")

    print(f"\n✓ Scraped {len(scraper.posts_data)} posts")
    print(f"✓ Data exported to my_custom_output/")


def example_data_analysis():
    """Example: Analyzing scraped data."""
    print("\n\nExample 4: Analyzing scraped data")
    print("-" * 50)

    scraper = RedditScraper(config_path="config.ini")
    scraper.scrape_subreddit(
        subreddit_name="datascience",
        limit=10,
        time_filter='month',
        sort='top'
    )

    # Analyze the data
    if scraper.posts_data:
        total_score = sum(post['score'] for post in scraper.posts_data)
        avg_score = total_score / len(scraper.posts_data)
        total_comments = sum(post['num_comments'] for post in scraper.posts_data)

        print(f"\n📊 Analysis Results:")
        print(f"  Total posts: {len(scraper.posts_data)}")
        print(f"  Average score: {avg_score:.2f}")
        print(f"  Total comments across all posts: {total_comments}")
        print(f"  Total comments scraped: {len(scraper.comments_data)}")

        # Find top post
        top_post = max(scraper.posts_data, key=lambda x: x['score'])
        print(f"\n🏆 Top post:")
        print(f"  Title: {top_post['title']}")
        print(f"  Score: {top_post['score']}")
        print(f"  URL: {top_post['permalink']}")


if __name__ == "__main__":
    print("=" * 50)
    print("Reddit Scraper - Example Usage")
    print("=" * 50)

    # Run examples
    # Uncomment the examples you want to run

    # example_basic_scrape()
    # example_hot_posts()
    # example_custom_output()
    # example_data_analysis()

    print("\n\n" + "=" * 50)
    print("Examples complete!")
    print("=" * 50)
    print("\nNote: Uncomment the example functions you want to run.")
    print("Make sure you have configured config.ini first!")
