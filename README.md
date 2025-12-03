# AWS re:Invent 2025 Updates Collector

An automated system for collecting AWS re:Invent 2025 announcements, updates, and blog posts from official AWS sources.

## Features

- 🔄 **Automated Collection**: Fetches updates from multiple AWS sources
- 📊 **Multiple Formats**: Saves data in both JSON and CSV formats
- ⏰ **Scheduled Runs**: Built-in scheduler for periodic updates
- 🛡️ **Error Handling**: Gracefully handles network issues and parsing errors
- 🔍 **Smart Filtering**: Focuses on re:Invent 2025 relevant content
- 📝 **Comprehensive Logging**: Detailed logs for monitoring and debugging
- 🎯 **Deduplication**: Automatically removes duplicate entries

## Data Sources

The collector fetches from these official AWS sources:

1. **AWS Blog - re:Invent Category**
   - URL: https://aws.amazon.com/blogs/aws/category/events/reinvent/
   - Type: Official AWS blog posts about re:Invent

2. **AWS What's New**
   - URL: https://aws.amazon.com/about-aws/whats-new/
   - Type: Product announcements and updates

3. **AWS re:Invent Main Page**
   - URL: https://aws.amazon.com/events/reinvent/
   - Type: Event information and announcements

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)
- Internet connection

### Setup

1. **Clone or download this repository**

2. **Create a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Quick Start - Manual Collection

The easiest way to collect updates:

```bash
# Make the script executable (Linux/Mac)
chmod +x run_collection.sh

# Run collection
./run_collection.sh
```

Or run directly with Python:

```bash
# Collect and save in both JSON and CSV formats
python3 reinvent_collector.py

# View the latest collected results
python3 reinvent_collector.py --view
```

### Command Line Options

**Main Collector (`reinvent_collector.py`)**

```bash
# Show help
python3 reinvent_collector.py --help

# Collect with custom output directory
python3 reinvent_collector.py --output-dir ./my_data

# Save only JSON format
python3 reinvent_collector.py --format json

# Save only CSV format
python3 reinvent_collector.py --format csv

# Save both formats (default)
python3 reinvent_collector.py --format both

# View latest results
python3 reinvent_collector.py --view
```

### Automated Scheduling

Run the scheduler to automatically collect updates at specified intervals:

```bash
# Run with default 24-hour interval
./run_scheduler.sh

# Run with custom interval (e.g., every 12 hours)
./run_scheduler.sh 12

# Or run directly with Python
python3 scheduler.py --interval 24
```

The scheduler will:
- Run an initial collection immediately
- Schedule periodic collections at the specified interval
- Continue running until stopped (Ctrl+C)
- Log all activities to `scheduler.log`

### Using Cron for Scheduling (Linux/Mac)

For production environments, you can use cron:

```bash
# Edit crontab
crontab -e

# Add entry to run daily at 9 AM
0 9 * * * cd /path/to/project && /path/to/venv/bin/python3 reinvent_collector.py >> cron.log 2>&1

# Or run every 6 hours
0 */6 * * * cd /path/to/project && /path/to/venv/bin/python3 reinvent_collector.py >> cron.log 2>&1
```

### Using Task Scheduler (Windows)

1. Open Task Scheduler
2. Create a new task
3. Set trigger (e.g., daily at 9 AM)
4. Set action: Run `python.exe` with argument `C:\path\to\reinvent_collector.py`
5. Set start in: `C:\path\to\project`

## Output Files

The collector creates the following files:

### Data Files (in `data/` directory)

1. **`reinvent_2025_latest.json`** - Latest collection in JSON format
   ```json
   {
     "collected_at": "2025-12-03T01:08:55.123456",
     "total_posts": 25,
     "posts": [
       {
         "title": "Announcing New Feature at re:Invent 2025",
         "date": "2025-12-02",
         "summary": "Description of the announcement...",
         "url": "https://aws.amazon.com/blogs/...",
         "category": "Compute",
         "source": "AWS Blog - re:Invent",
         "collected_at": "2025-12-03T01:08:55.123456"
       }
     ]
   }
   ```

2. **`reinvent_2025_latest.csv`** - Latest collection in CSV format
   - Columns: title, date, summary, url, category, source, collected_at
   - Easy to open in Excel, Google Sheets, or any data analysis tool

3. **Timestamped backups**: `reinvent_2025_updates_YYYYMMDD_HHMMSS.json|csv`
   - Automatic timestamped copies for historical tracking

### Log Files

1. **`reinvent_collector.log`** - Collection activity logs
2. **`scheduler.log`** - Scheduler activity logs (if using scheduler)

## Data Structure

Each collected post contains:

| Field | Type | Description |
|-------|------|-------------|
| `title` | string | Announcement or post title |
| `date` | string | Publication date (YYYY-MM-DD) |
| `summary` | string | Brief description or excerpt (max 500 chars) |
| `url` | string | Direct link to the full content |
| `category` | string | Content category or tag |
| `source` | string | Name of the AWS source |
| `collected_at` | string | Timestamp when data was collected (ISO format) |

## Configuration

Edit `config.json` to customize behavior:

```json
{
  "collection": {
    "output_directory": "data",
    "save_formats": ["json", "csv"],
    "max_posts_per_source": 20
  },
  "scheduler": {
    "enabled": false,
    "interval_hours": 24,
    "run_on_start": true
  },
  "network": {
    "timeout_seconds": 30,
    "retry_attempts": 3,
    "delay_between_requests": 1
  }
}
```

## Error Handling

The system handles common issues gracefully:

- **Network Errors**: Logs error and skips problematic source
- **Parsing Errors**: Logs warning and continues with other articles
- **Missing Data**: Uses defaults for optional fields
- **Timeouts**: 30-second timeout per request
- **Rate Limiting**: 1-second delay between requests

All errors are logged to `reinvent_collector.log` for troubleshooting.

## Troubleshooting

### Issue: No posts collected

**Solution:**
- Check internet connection
- Verify AWS websites are accessible
- Check logs in `reinvent_collector.log`
- Try increasing timeout in configuration

### Issue: Import errors

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Issue: Permission denied (Linux/Mac)

**Solution:**
```bash
# Make scripts executable
chmod +x run_collection.sh run_scheduler.sh
```

### Issue: Module not found

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Linux/Mac
# Or
venv\Scripts\activate  # Windows

# Reinstall requirements
pip install -r requirements.txt
```

## Examples

### Example 1: Daily Automated Collection

```bash
# Set up daily collection using cron
crontab -e

# Add this line (runs daily at 8 AM)
0 8 * * * cd /home/user/reinvent-collector && ./venv/bin/python3 reinvent_collector.py
```

### Example 2: View Latest Results

```bash
# Collect data
python3 reinvent_collector.py

# View in terminal
python3 reinvent_collector.py --view

# Or open the CSV in Excel/Sheets
# File: data/reinvent_2025_latest.csv
```

### Example 3: Integration with Data Analysis

```python
import json

# Load collected data
with open('data/reinvent_2025_latest.json', 'r') as f:
    data = json.load(f)

# Analyze posts
posts = data['posts']
print(f"Total updates: {len(posts)}")

# Group by category
categories = {}
for post in posts:
    cat = post['category']
    categories[cat] = categories.get(cat, 0) + 1

print("Updates by category:")
for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
    print(f"  {cat}: {count}")
```

### Example 4: Continuous Monitoring

```bash
# Run scheduler in background with nohup
nohup python3 scheduler.py --interval 6 > scheduler_output.log 2>&1 &

# Check if running
ps aux | grep scheduler.py

# Stop scheduler
pkill -f scheduler.py
```

## Advanced Usage

### Custom Source Integration

To add custom AWS sources, edit `reinvent_collector.py`:

```python
self.sources = [
    # ... existing sources ...
    {
        'name': 'Custom AWS Source',
        'url': 'https://aws.amazon.com/custom-page/',
        'type': 'blog'  # or 'news', 'event'
    }
]
```

### Filter Customization

Modify the `_filter_reinvent_2025()` method to adjust content filtering:

```python
keywords = [
    'reinvent', 're:invent', 'reinvent 2025',
    'custom-keyword',  # Add your keywords
]
```

## Best Practices

1. **Regular Collections**: Run at least daily during re:Invent season
2. **Backup Data**: Keep timestamped versions for historical analysis
3. **Monitor Logs**: Check logs regularly for errors or issues
4. **Respectful Crawling**: Use default delays between requests
5. **Data Validation**: Periodically verify collected data quality

## System Requirements

- **Python**: 3.7+
- **Memory**: 512MB minimum
- **Disk**: 100MB for application and data
- **Network**: Stable internet connection
- **OS**: Linux, macOS, or Windows

## Dependencies

- `requests` (2.31.0+): HTTP requests
- `beautifulsoup4` (4.12.0+): HTML parsing
- `schedule` (1.2.0+): Task scheduling
- `lxml` (4.9.0+): XML/HTML parser

## Security Notes

- No authentication credentials required
- No AWS API keys needed (uses public websites)
- No sensitive data stored
- All sources are public AWS pages
- Safe for automated execution

## Performance

- Collection time: 30-60 seconds (depends on network)
- Memory usage: ~50MB during execution
- Storage: ~1-5MB per day (varies by update volume)
- Network usage: ~2-5MB per collection run

## Limitations

- Depends on AWS website HTML structure (may break if AWS redesigns sites)
- Limited to publicly accessible AWS sources
- No real-time updates (periodic collection only)
- Subject to AWS website availability

## Future Enhancements

Possible improvements:
- RSS feed integration
- Email notifications for new updates
- Web dashboard for viewing results
- Database storage (SQLite/PostgreSQL)
- API endpoint for accessing collected data
- Docker containerization
- Webhook support for CI/CD integration

## Contributing

To modify or extend the collector:

1. Fork/clone the repository
2. Make your changes
3. Test thoroughly
4. Document new features
5. Submit pull request (if applicable)

## Support

For issues or questions:
1. Check logs: `reinvent_collector.log`
2. Review troubleshooting section
3. Verify dependencies are installed
4. Check AWS source website availability

## License

This project is provided as-is for collecting publicly available AWS information.

## Changelog

### Version 1.0.0 (2025-12-03)
- Initial release
- Multi-source collection support
- JSON and CSV output formats
- Automated scheduling
- Error handling and logging
- Deduplication
- CLI interface

---

**Happy Collecting! 🎉**

For AWS re:Invent 2025 information, visit: https://reinvent.awsevents.com/
