# Quick Start Guide - AWS re:Invent 2025 Collector

## 60-Second Setup

```bash
# 1. Install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Run your first collection
python3 reinvent_collector.py

# 3. View the results
python3 reinvent_collector.py --view
```

## What You Get

After running, check the `data/` directory for:
- `reinvent_2025_latest.json` - All updates in JSON format
- `reinvent_2025_latest.csv` - All updates in CSV format (open in Excel)

## Automated Collection

### Option 1: Using the scheduler (runs continuously)
```bash
./run_scheduler.sh 24  # Collects every 24 hours
```

### Option 2: Using cron (Linux/Mac)
```bash
crontab -e
# Add this line to run daily at 9 AM:
0 9 * * * cd /path/to/project && /path/to/venv/bin/python3 reinvent_collector.py
```

## Need More Info?

- **Full Documentation**: See `README.md`
- **Complete Guide**: See `AWS_REINVENT_2025_UPDATES.md`
- **Configuration**: Edit `config.json`
- **Logs**: Check `reinvent_collector.log`

## Troubleshooting

**Problem**: Module not found error
```bash
source venv/bin/activate  # Activate virtual environment
pip install -r requirements.txt
```

**Problem**: Permission denied
```bash
chmod +x run_collection.sh run_scheduler.sh
```

That's it! You're ready to collect AWS re:Invent 2025 updates! 🎉
