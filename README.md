# Reddy - Reddit Subreddit Scraper

A comprehensive Python tool for scraping data from Reddit subreddits using the official Reddit API (PRAW). Export post and comment data to JSON and CSV formats with full thread structure preservation.

## Features

- **Comprehensive Data Extraction**
  - Post metadata (title, author, score, timestamps, URLs, flair, etc.)
  - Full comment threads with hierarchical structure
  - Comment depth tracking and parent-child relationships

- **Flexible Configuration**
  - Multiple sort options (hot, new, top, rising)
  - Time period filtering (hour, day, week, month, year, all)
  - Customizable post limits

- **User-Friendly**
  - Real-time progress indicators
  - Detailed logging to file and console
  - Clear error messages and handling

- **Export Formats**
  - JSON (structured, human-readable)
  - CSV (spreadsheet-compatible)
  - Both formats with timestamps for organization

- **API Best Practices**
  - Built-in rate limiting
  - Automatic retry on rate limit errors
  - Respects Reddit API guidelines

## Table of Contents

- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Data Structure](#data-structure)
- [Examples](#examples)
- [Troubleshooting](#troubleshooting)
- [API Rate Limits](#api-rate-limits)
- [Contributing](#contributing)
- [License](#license)

## Installation

### Prerequisites

- Python 3.7 or higher
- Reddit account
- Reddit API credentials

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/reddy.git
cd reddy
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

### Step 1: Get Reddit API Credentials

1. Go to https://www.reddit.com/prefs/apps
2. Scroll down and click "Create App" or "Create Another App"
3. Fill in the form:
   - **name**: Choose any name (e.g., "RedditScraper")
   - **App type**: Select "script"
   - **description**: Optional
   - **about url**: Optional
   - **redirect uri**: Enter `http://localhost:8080` (required but not used)
4. Click "Create app"
5. Note down your credentials:
   - **client_id**: The string under "personal use script"
   - **client_secret**: The string next to "secret"

### Step 2: Create Configuration File

```bash
# Copy the template
cp config.ini.template config.ini

# Edit config.ini with your credentials
nano config.ini  # or use your preferred editor
```

### Step 3: Fill in Your Credentials

Edit `config.ini`:

```ini
[reddit]
client_id = YOUR_CLIENT_ID_HERE
client_secret = YOUR_CLIENT_SECRET_HERE
user_agent = linux:redditscaper:v1.0.0 (by /u/yourusername)
```

**Important**: Replace the placeholders with your actual credentials. The `user_agent` should follow the format: `<platform>:<app ID>:<version> (by /u/<reddit username>)`

## Usage

### Basic Usage

```bash
python reddit_scraper.py SUBREDDIT_NAME
```

### Command-Line Options

```
positional arguments:
  subreddit             Name of the subreddit to scrape

optional arguments:
  -h, --help            Show help message and exit
  -l, --limit LIMIT     Maximum number of posts to scrape (default: 1000)
  -t, --time-filter {hour,day,week,month,year,all}
                        Time filter for top posts (default: all)
  -s, --sort {hot,new,top,rising}
                        Sort method (default: top)
  -c, --config CONFIG   Path to configuration file (default: config.ini)
  -o, --output OUTPUT   Output directory (default: output)
  --json-only          Export only to JSON format
  --csv-only           Export only to CSV format
```

## Examples

### Example 1: Scrape Top 100 Posts from r/python

```bash
python reddit_scraper.py python -l 100 -t all
```

### Example 2: Scrape Hot Posts from r/programming

```bash
python reddit_scraper.py programming -s hot -l 200
```

### Example 3: Scrape Top Posts from Past Week

```bash
python reddit_scraper.py learnpython -l 500 -t week -s top
```

### Example 4: Export Only to JSON

```bash
python reddit_scraper.py datascience -l 300 --json-only
```

### Example 5: Custom Output Directory

```bash
python reddit_scraper.py MachineLearning -l 100 -o ./my_data
```

## Data Structure

### Posts Data

Each post includes the following fields:

| Field | Description |
|-------|-------------|
| `post_id` | Unique identifier for the post |
| `title` | Post title |
| `author` | Username of post author |
| `created_utc` | Unix timestamp |
| `created_date` | ISO formatted date/time |
| `score` | Net upvotes (upvotes - downvotes) |
| `upvote_ratio` | Ratio of upvotes to total votes |
| `num_comments` | Number of comments |
| `url` | Link URL (for link posts) |
| `permalink` | Reddit URL to the post |
| `is_self` | Whether it's a text post |
| `selftext` | Text content (for text posts) |
| `link_flair_text` | Post flair (if any) |
| `over_18` | NSFW status |
| `spoiler` | Spoiler status |
| `stickied` | Whether post is stickied |
| `subreddit` | Subreddit name |

### Comments Data

Each comment includes the following fields:

| Field | Description |
|-------|-------------|
| `comment_id` | Unique identifier for the comment |
| `post_id` | ID of parent post |
| `parent_id` | ID of parent comment or post |
| `author` | Username of comment author |
| `body` | Comment text content |
| `score` | Comment score |
| `created_utc` | Unix timestamp |
| `created_date` | ISO formatted date/time |
| `depth` | Nesting level (0 = top-level) |
| `is_submitter` | Whether author is post creator |
| `stickied` | Whether comment is stickied |
| `controversiality` | Controversiality score |

## Output Files

After scraping, you'll find the following in your output directory:

```
output/
├── posts_20250127_143052.json      # Posts in JSON format
├── posts_20250127_143052.csv       # Posts in CSV format
├── comments_20250127_143052.json   # Comments in JSON format
└── comments_20250127_143052.csv    # Comments in CSV format

logs/
└── scraper_20250127_143052.log     # Detailed log file
```

Files are timestamped to prevent overwrites.

## Troubleshooting

### Error: "Configuration file not found"

**Solution**: Make sure you've created `config.ini` from the template:
```bash
cp config.ini.template config.ini
```

### Error: "Access forbidden"

**Possible causes**:
- The subreddit is private
- The subreddit is banned
- Your credentials are incorrect

**Solution**: Verify the subreddit exists and is public. Check your credentials in `config.ini`.

### Error: "Rate limit exceeded"

**Solution**: The scraper automatically handles rate limits by waiting. If you see this frequently:
- Reduce the number of posts with `-l`
- Wait a few minutes before trying again
- Reddit allows 60 requests per minute for authenticated users

### No comments scraped

**Possible causes**:
- Posts don't have comments yet
- Comments were deleted
- API timeout

**Solution**: Check the log file in `logs/` directory for specific errors.

## API Rate Limits

Reddit's API has the following limits:

- **60 requests per minute** for authenticated users
- The scraper automatically handles rate limiting
- For large scrapes (1000+ posts), expect several minutes of runtime

**Tips for large scrapes**:
- Be patient and let the scraper complete
- Use smaller batches if needed
- Check logs for progress information

## Project Structure

```
reddy/
├── reddit_scraper.py          # Main scraper script
├── requirements.txt           # Python dependencies
├── config.ini.template        # Configuration template
├── config.ini                 # Your credentials (gitignored)
├── .gitignore                 # Git ignore rules
├── README.md                  # This file
├── output/                    # Scraped data (created automatically)
└── logs/                      # Log files (created automatically)
```

## Best Practices

1. **Start Small**: Test with a small limit (e.g., `-l 10`) first
2. **Check Logs**: Always review log files for issues
3. **Respect Reddit**: Don't scrape too aggressively
4. **Backup Data**: Keep backups of important scrapes
5. **Keep Credentials Safe**: Never commit `config.ini` to version control

## Technical Details

### Dependencies

- **praw**: Python Reddit API Wrapper - official Reddit API library
- **prawcore**: Core functionality for PRAW
- **tqdm**: Progress bars for better UX
- **configparser**: Configuration file parsing (standard library)

### Thread Structure

Comments maintain their hierarchical structure through:
- `parent_id`: Links to parent comment or post
- `depth`: Nesting level (0 = top-level, 1 = first reply, etc.)

This allows you to reconstruct the complete conversation tree.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with [PRAW](https://praw.readthedocs.io/) - Python Reddit API Wrapper
- Progress bars by [tqdm](https://github.com/tqdm/tqdm)

## Disclaimer

This tool is for educational and research purposes. Always comply with Reddit's:
- [API Terms of Use](https://www.reddit.com/wiki/api-terms)
- [User Agreement](https://www.redditinc.com/policies/user-agreement)
- [Data API Terms](https://www.reddit.com/wiki/api)

Be respectful of Reddit's servers and the communities you're scraping.

## Support

If you encounter issues:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review log files in `logs/` directory
3. Open an issue on GitHub with:
   - Error message
   - Command you ran
   - Relevant log entries

---

Made with ❤️ for the Reddit community
