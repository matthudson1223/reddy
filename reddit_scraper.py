#!/usr/bin/env python3
"""
Reddit Subreddit Scraper

A comprehensive tool for scraping data from Reddit subreddits using PRAW.
Exports data to JSON and CSV formats with support for post and comment scraping.
"""

import praw
import prawcore
import json
import csv
import logging
import time
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
import argparse
import configparser
from tqdm import tqdm
import sys


class RedditScraper:
    """Main Reddit scraper class for extracting subreddit data."""

    def __init__(self, config_path: str = "config.ini"):
        """
        Initialize the Reddit scraper.

        Args:
            config_path: Path to configuration file containing Reddit API credentials
        """
        self.config = self._load_config(config_path)
        self.reddit = self._initialize_reddit()
        self.logger = self._setup_logging()

        # Data storage
        self.posts_data = []
        self.comments_data = []

        # Rate limiting
        self.request_count = 0
        self.request_limit = 60  # PRAW handles most rate limiting, but we add extra safety
        self.request_window = 60  # seconds
        self.window_start = time.time()

    def _load_config(self, config_path: str) -> configparser.ConfigParser:
        """Load configuration from file."""
        config = configparser.ConfigParser()

        if not Path(config_path).exists():
            raise FileNotFoundError(
                f"Configuration file not found: {config_path}\n"
                "Please create a config.ini file based on config.ini.template"
            )

        config.read(config_path)
        return config

    def _initialize_reddit(self) -> praw.Reddit:
        """Initialize PRAW Reddit instance with credentials from config."""
        try:
            reddit = praw.Reddit(
                client_id=self.config['reddit']['client_id'],
                client_secret=self.config['reddit']['client_secret'],
                user_agent=self.config['reddit']['user_agent'],
                username=self.config.get('reddit', 'username', fallback=None),
                password=self.config.get('reddit', 'password', fallback=None)
            )

            # Test the connection
            reddit.user.me()
            return reddit
        except Exception as e:
            print(f"Error initializing Reddit connection: {e}")
            print("Please verify your credentials in config.ini")
            sys.exit(1)

    def _setup_logging(self) -> logging.Logger:
        """Set up logging configuration."""
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_dir / f"scraper_{timestamp}.log"

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )

        logger = logging.getLogger(__name__)
        logger.info(f"Logging initialized. Log file: {log_file}")
        return logger

    def _check_rate_limit(self):
        """Implement additional rate limiting to be respectful to Reddit API."""
        self.request_count += 1

        elapsed = time.time() - self.window_start

        if elapsed < self.request_window:
            if self.request_count >= self.request_limit:
                sleep_time = self.request_window - elapsed
                self.logger.info(f"Rate limit reached. Sleeping for {sleep_time:.2f} seconds...")
                time.sleep(sleep_time)
                self.request_count = 0
                self.window_start = time.time()
        else:
            self.request_count = 0
            self.window_start = time.time()

    def _extract_post_data(self, post) -> Dict[str, Any]:
        """
        Extract relevant data from a Reddit post.

        Args:
            post: PRAW Submission object

        Returns:
            Dictionary containing post data
        """
        try:
            post_data = {
                'post_id': post.id,
                'title': post.title,
                'author': str(post.author) if post.author else '[deleted]',
                'created_utc': post.created_utc,
                'created_date': datetime.fromtimestamp(post.created_utc).isoformat(),
                'score': post.score,
                'upvote_ratio': post.upvote_ratio,
                'num_comments': post.num_comments,
                'url': post.url,
                'permalink': f"https://reddit.com{post.permalink}",
                'is_self': post.is_self,
                'selftext': post.selftext if post.is_self else '',
                'link_flair_text': post.link_flair_text if post.link_flair_text else '',
                'over_18': post.over_18,
                'spoiler': post.spoiler,
                'stickied': post.stickied,
                'subreddit': str(post.subreddit)
            }

            return post_data
        except Exception as e:
            self.logger.error(f"Error extracting post data for post {post.id}: {e}")
            return None

    def _extract_comment_data(self, comment, post_id: str, depth: int = 0,
                             parent_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Extract relevant data from a Reddit comment.

        Args:
            comment: PRAW Comment object
            post_id: ID of the parent post
            depth: Depth level in the comment thread
            parent_id: ID of the parent comment (if any)

        Returns:
            Dictionary containing comment data
        """
        try:
            comment_data = {
                'comment_id': comment.id,
                'post_id': post_id,
                'parent_id': parent_id if parent_id else post_id,
                'author': str(comment.author) if comment.author else '[deleted]',
                'body': comment.body,
                'score': comment.score,
                'created_utc': comment.created_utc,
                'created_date': datetime.fromtimestamp(comment.created_utc).isoformat(),
                'depth': depth,
                'is_submitter': comment.is_submitter,
                'stickied': comment.stickied,
                'controversiality': comment.controversiality
            }

            return comment_data
        except Exception as e:
            self.logger.error(f"Error extracting comment data: {e}")
            return None

    def _scrape_comments_recursive(self, comment, post_id: str, depth: int = 0,
                                   parent_id: Optional[str] = None, pbar: Optional[tqdm] = None):
        """
        Recursively scrape comments and their replies.

        Args:
            comment: PRAW Comment object or MoreComments object
            post_id: ID of the parent post
            depth: Current depth in the comment tree
            parent_id: ID of the parent comment
            pbar: Progress bar for comment scraping
        """
        # Skip MoreComments objects
        if isinstance(comment, praw.models.MoreComments):
            return

        try:
            # Extract comment data
            comment_data = self._extract_comment_data(comment, post_id, depth, parent_id)
            if comment_data:
                self.comments_data.append(comment_data)
                if pbar:
                    pbar.update(1)

            # Recursively process replies
            if hasattr(comment, 'replies'):
                for reply in comment.replies:
                    self._scrape_comments_recursive(
                        reply, post_id, depth + 1, comment.id, pbar
                    )
        except Exception as e:
            self.logger.error(f"Error scraping comment: {e}")

    def scrape_subreddit(self, subreddit_name: str, limit: int = 1000,
                        time_filter: str = 'all', sort: str = 'top') -> None:
        """
        Scrape posts and comments from a subreddit.

        Args:
            subreddit_name: Name of the subreddit to scrape
            limit: Maximum number of posts to scrape
            time_filter: Time filter (hour, day, week, month, year, all)
            sort: Sort method (hot, new, top, rising)
        """
        self.logger.info(f"Starting scrape of r/{subreddit_name}")
        self.logger.info(f"Parameters: limit={limit}, time_filter={time_filter}, sort={sort}")

        try:
            subreddit = self.reddit.subreddit(subreddit_name)

            # Get posts based on sort method
            if sort == 'top':
                posts = subreddit.top(time_filter=time_filter, limit=limit)
            elif sort == 'hot':
                posts = subreddit.hot(limit=limit)
            elif sort == 'new':
                posts = subreddit.new(limit=limit)
            elif sort == 'rising':
                posts = subreddit.rising(limit=limit)
            else:
                self.logger.error(f"Invalid sort method: {sort}")
                return

            # Convert to list to get count for progress bar
            posts_list = list(posts)
            total_posts = len(posts_list)
            self.logger.info(f"Found {total_posts} posts to scrape")

            # Scrape posts with progress bar
            for post in tqdm(posts_list, desc="Scraping posts", unit="post"):
                try:
                    self._check_rate_limit()

                    # Extract post data
                    post_data = self._extract_post_data(post)
                    if post_data:
                        self.posts_data.append(post_data)

                    # Scrape comments for this post
                    self.logger.info(f"Scraping comments for post: {post.id}")

                    # Replace MoreComments to get all comments
                    try:
                        post.comments.replace_more(limit=None)
                        comment_count = len(post.comments.list())

                        with tqdm(total=comment_count, desc=f"  Comments for {post.id}",
                                 unit="comment", leave=False) as pbar:
                            for comment in post.comments.list():
                                if not isinstance(comment, praw.models.MoreComments):
                                    # Get top-level comments (depth will be calculated in recursive function)
                                    if comment.parent_id.startswith('t3_'):  # t3_ prefix indicates post
                                        self._scrape_comments_recursive(comment, post.id, 0, None, pbar)

                    except prawcore.exceptions.TooManyRequests as e:
                        self.logger.warning(f"Rate limit hit for post {post.id}: {e}")
                        time.sleep(60)
                    except Exception as e:
                        self.logger.error(f"Error scraping comments for post {post.id}: {e}")

                except Exception as e:
                    self.logger.error(f"Error processing post: {e}")
                    continue

            self.logger.info(f"Scraping complete. Posts: {len(self.posts_data)}, Comments: {len(self.comments_data)}")

        except prawcore.exceptions.Redirect:
            self.logger.error(f"Subreddit r/{subreddit_name} does not exist")
        except prawcore.exceptions.Forbidden:
            self.logger.error(f"Access forbidden to r/{subreddit_name} (private or banned)")
        except Exception as e:
            self.logger.error(f"Error scraping subreddit: {e}")

    def export_to_json(self, output_dir: str = "output") -> None:
        """
        Export scraped data to JSON files.

        Args:
            output_dir: Directory to save output files
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Export posts
        posts_file = output_path / f"posts_{timestamp}.json"
        with open(posts_file, 'w', encoding='utf-8') as f:
            json.dump(self.posts_data, f, indent=2, ensure_ascii=False)
        self.logger.info(f"Posts exported to {posts_file}")

        # Export comments
        comments_file = output_path / f"comments_{timestamp}.json"
        with open(comments_file, 'w', encoding='utf-8') as f:
            json.dump(self.comments_data, f, indent=2, ensure_ascii=False)
        self.logger.info(f"Comments exported to {comments_file}")

    def export_to_csv(self, output_dir: str = "output") -> None:
        """
        Export scraped data to CSV files.

        Args:
            output_dir: Directory to save output files
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Export posts
        if self.posts_data:
            posts_file = output_path / f"posts_{timestamp}.csv"
            with open(posts_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.posts_data[0].keys())
                writer.writeheader()
                writer.writerows(self.posts_data)
            self.logger.info(f"Posts exported to {posts_file}")

        # Export comments
        if self.comments_data:
            comments_file = output_path / f"comments_{timestamp}.csv"
            with open(comments_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.comments_data[0].keys())
                writer.writeheader()
                writer.writerows(self.comments_data)
            self.logger.info(f"Comments exported to {comments_file}")


def main():
    """Main entry point for the scraper."""
    parser = argparse.ArgumentParser(
        description='Scrape data from Reddit subreddits',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Scrape top 100 posts from r/python from all time
  python reddit_scraper.py python -l 100 -t all

  # Scrape top 500 posts from r/programming from past week
  python reddit_scraper.py programming -l 500 -t week

  # Scrape hot posts from r/learnpython
  python reddit_scraper.py learnpython -s hot -l 200
        """
    )

    parser.add_argument('subreddit', help='Name of the subreddit to scrape')
    parser.add_argument('-l', '--limit', type=int, default=1000,
                       help='Maximum number of posts to scrape (default: 1000)')
    parser.add_argument('-t', '--time-filter', choices=['hour', 'day', 'week', 'month', 'year', 'all'],
                       default='all', help='Time filter for top posts (default: all)')
    parser.add_argument('-s', '--sort', choices=['hot', 'new', 'top', 'rising'],
                       default='top', help='Sort method (default: top)')
    parser.add_argument('-c', '--config', default='config.ini',
                       help='Path to configuration file (default: config.ini)')
    parser.add_argument('-o', '--output', default='output',
                       help='Output directory for exported files (default: output)')
    parser.add_argument('--json-only', action='store_true',
                       help='Export only to JSON format')
    parser.add_argument('--csv-only', action='store_true',
                       help='Export only to CSV format')

    args = parser.parse_args()

    try:
        # Initialize scraper
        scraper = RedditScraper(config_path=args.config)

        # Scrape subreddit
        scraper.scrape_subreddit(
            subreddit_name=args.subreddit,
            limit=args.limit,
            time_filter=args.time_filter,
            sort=args.sort
        )

        # Export data
        if args.json_only:
            scraper.export_to_json(output_dir=args.output)
        elif args.csv_only:
            scraper.export_to_csv(output_dir=args.output)
        else:
            scraper.export_to_json(output_dir=args.output)
            scraper.export_to_csv(output_dir=args.output)

        print("\n✓ Scraping completed successfully!")
        print(f"  Posts scraped: {len(scraper.posts_data)}")
        print(f"  Comments scraped: {len(scraper.comments_data)}")
        print(f"  Output directory: {args.output}")

    except KeyboardInterrupt:
        print("\n\nScraping interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
