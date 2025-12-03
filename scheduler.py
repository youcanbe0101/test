#!/usr/bin/env python3
"""
Automated scheduler for AWS re:Invent 2025 Updates Collector
Runs collection at specified intervals
"""

import schedule
import time
import logging
from datetime import datetime
from reinvent_collector import run_collection
import argparse
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class CollectionScheduler:
    """Schedules automated collection runs"""
    
    def __init__(self, interval_hours: int = 24, output_dir: str = "data"):
        self.interval_hours = interval_hours
        self.output_dir = output_dir
        self.run_count = 0
        
    def run_scheduled_collection(self):
        """Run collection with error handling"""
        self.run_count += 1
        logger.info(f"Starting scheduled collection run #{self.run_count}")
        
        try:
            posts = run_collection(output_dir=self.output_dir)
            if posts:
                logger.info(f"Scheduled run #{self.run_count} completed: {len(posts)} posts collected")
            else:
                logger.warning(f"Scheduled run #{self.run_count} completed with no posts")
        except Exception as e:
            logger.error(f"Error in scheduled run #{self.run_count}: {str(e)}", exc_info=True)
    
    def start(self):
        """Start the scheduler"""
        logger.info("="*60)
        logger.info("AWS re:Invent Collector Scheduler - Starting")
        logger.info(f"Collection interval: Every {self.interval_hours} hours")
        logger.info(f"Output directory: {self.output_dir}")
        logger.info("="*60)
        
        # Run immediately on start
        logger.info("Running initial collection...")
        self.run_scheduled_collection()
        
        # Schedule periodic runs
        schedule.every(self.interval_hours).hours.do(self.run_scheduled_collection)
        
        logger.info(f"Scheduler started. Next run in {self.interval_hours} hours.")
        logger.info("Press Ctrl+C to stop.")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("\nScheduler stopped by user")
            logger.info(f"Total runs completed: {self.run_count}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Automated scheduler for AWS re:Invent 2025 updates collection'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=24,
        help='Collection interval in hours (default: 24)'
    )
    parser.add_argument(
        '--output-dir',
        default='data',
        help='Output directory for collected data (default: data)'
    )
    
    args = parser.parse_args()
    
    if args.interval < 1:
        logger.error("Interval must be at least 1 hour")
        sys.exit(1)
    
    scheduler = CollectionScheduler(
        interval_hours=args.interval,
        output_dir=args.output_dir
    )
    
    scheduler.start()


if __name__ == '__main__':
    main()
