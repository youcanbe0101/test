#!/usr/bin/env python3
"""
AWS re:Invent 2025 Updates Collector
Fetches and stores announcements from AWS re:Invent 2025 sources
"""

import requests
from bs4 import BeautifulSoup
import json
import csv
from datetime import datetime
from typing import List, Dict, Optional
import logging
import sys
import argparse
from pathlib import Path
import time
import re

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('reinvent_collector.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class AWSReInventCollector:
    """Collects AWS re:Invent 2025 announcements and blog posts"""
    
    def __init__(self, output_dir: str = "data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Target URLs for AWS re:Invent updates
        self.sources = [
            {
                'name': 'AWS Blog - re:Invent',
                'url': 'https://aws.amazon.com/blogs/aws/category/events/reinvent/',
                'type': 'blog'
            },
            {
                'name': 'AWS What\'s New',
                'url': 'https://aws.amazon.com/about-aws/whats-new/',
                'type': 'news'
            },
            {
                'name': 'AWS re:Invent Main',
                'url': 'https://aws.amazon.com/events/reinvent/',
                'type': 'event'
            }
        ]
        
        # HTTP headers to mimic browser request
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        }
        
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.timeout = 30
        
    def fetch_page(self, url: str) -> Optional[str]:
        """Fetch HTML content from URL with error handling"""
        try:
            logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            return None
    
    def parse_blog_posts(self, html: str, source_name: str) -> List[Dict]:
        """Parse AWS blog posts from HTML"""
        posts = []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # AWS blog structure - find article elements
            articles = soup.find_all('article', class_='blog-post')
            
            # Fallback to other common patterns
            if not articles:
                articles = soup.find_all('div', class_='blog-post')
            if not articles:
                articles = soup.find_all('article')
            
            for article in articles[:20]:  # Limit to 20 most recent
                try:
                    post_data = self._extract_post_data(article, source_name)
                    if post_data:
                        posts.append(post_data)
                except Exception as e:
                    logger.warning(f"Error parsing article: {str(e)}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error parsing HTML: {str(e)}")
        
        return posts
    
    def _extract_post_data(self, article, source_name: str) -> Optional[Dict]:
        """Extract data from a single article/post element"""
        post = {}
        
        # Extract title
        title_elem = (
            article.find('h2') or 
            article.find('h3') or 
            article.find('a', class_='title') or
            article.find(['h1', 'h4'])
        )
        
        if title_elem:
            post['title'] = title_elem.get_text(strip=True)
            
            # Extract URL from title link
            link = title_elem.find('a') if title_elem.name != 'a' else title_elem
            if link and link.get('href'):
                url = link.get('href')
                if not url.startswith('http'):
                    url = 'https://aws.amazon.com' + url
                post['url'] = url
        
        # Extract date
        date_elem = (
            article.find('time') or
            article.find('span', class_='date') or
            article.find('div', class_='date')
        )
        
        if date_elem:
            date_text = date_elem.get('datetime') or date_elem.get_text(strip=True)
            post['date'] = self._parse_date(date_text)
        else:
            post['date'] = datetime.now().strftime('%Y-%m-%d')
        
        # Extract summary/description
        summary_elem = (
            article.find('p', class_='summary') or
            article.find('div', class_='summary') or
            article.find('p')
        )
        
        if summary_elem:
            post['summary'] = summary_elem.get_text(strip=True)[:500]  # Limit length
        else:
            post['summary'] = ''
        
        # Add metadata
        post['source'] = source_name
        post['category'] = self._extract_category(article)
        post['collected_at'] = datetime.now().isoformat()
        
        # Only return if we have at least title
        return post if post.get('title') else None
    
    def _parse_date(self, date_str: str) -> str:
        """Parse date string to standard format"""
        try:
            # Try ISO format
            if 'T' in date_str:
                dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                return dt.strftime('%Y-%m-%d')
            
            # Try common date formats
            formats = [
                '%Y-%m-%d',
                '%B %d, %Y',
                '%b %d, %Y',
                '%d %B %Y',
                '%m/%d/%Y'
            ]
            
            for fmt in formats:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    return dt.strftime('%Y-%m-%d')
                except ValueError:
                    continue
                    
        except Exception as e:
            logger.debug(f"Date parse error: {str(e)}")
        
        return datetime.now().strftime('%Y-%m-%d')
    
    def _extract_category(self, article) -> str:
        """Extract category/tags from article"""
        category_elem = (
            article.find('span', class_='category') or
            article.find('div', class_='category') or
            article.find('a', class_='category-link')
        )
        
        if category_elem:
            return category_elem.get_text(strip=True)
        
        return 'General'
    
    def parse_whats_new(self, html: str, source_name: str) -> List[Dict]:
        """Parse What's New page"""
        posts = []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # What's New specific structure
            items = soup.find_all('div', class_='lb-content-item')
            
            if not items:
                # Fallback patterns
                items = soup.find_all('div', class_='aws-text-box')[:20]
            
            for item in items[:20]:
                try:
                    post = {}
                    
                    # Extract title and URL
                    link = item.find('a')
                    if link:
                        post['title'] = link.get_text(strip=True)
                        post['url'] = link.get('href', '')
                        if not post['url'].startswith('http'):
                            post['url'] = 'https://aws.amazon.com' + post['url']
                    
                    # Extract date
                    date_elem = item.find('time') or item.find('span', class_='date')
                    if date_elem:
                        date_text = date_elem.get('datetime') or date_elem.get_text(strip=True)
                        post['date'] = self._parse_date(date_text)
                    else:
                        post['date'] = datetime.now().strftime('%Y-%m-%d')
                    
                    # Extract description
                    desc_elem = item.find('p') or item.find('div', class_='description')
                    post['summary'] = desc_elem.get_text(strip=True)[:500] if desc_elem else ''
                    
                    post['source'] = source_name
                    post['category'] = 'What\'s New'
                    post['collected_at'] = datetime.now().isoformat()
                    
                    if post.get('title'):
                        posts.append(post)
                        
                except Exception as e:
                    logger.warning(f"Error parsing What's New item: {str(e)}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error parsing What's New HTML: {str(e)}")
        
        return posts
    
    def collect_all(self) -> List[Dict]:
        """Collect updates from all sources"""
        all_posts = []
        
        for source in self.sources:
            logger.info(f"Collecting from: {source['name']}")
            
            html = self.fetch_page(source['url'])
            if not html:
                logger.warning(f"Skipping {source['name']} - failed to fetch")
                continue
            
            # Add small delay between requests
            time.sleep(1)
            
            # Parse based on source type
            if source['type'] == 'news':
                posts = self.parse_whats_new(html, source['name'])
            else:
                posts = self.parse_blog_posts(html, source['name'])
            
            logger.info(f"Collected {len(posts)} posts from {source['name']}")
            all_posts.extend(posts)
        
        # Filter for re:Invent 2025 related content
        reinvent_posts = self._filter_reinvent_2025(all_posts)
        logger.info(f"Total re:Invent 2025 related posts: {len(reinvent_posts)}")
        
        return reinvent_posts
    
    def _filter_reinvent_2025(self, posts: List[Dict]) -> List[Dict]:
        """Filter posts for re:Invent 2025 relevance"""
        keywords = [
            'reinvent', 're:invent', 'reinvent 2025', 're:invent 2025',
            'reinvent2025', 'las vegas 2025'
        ]
        
        filtered = []
        for post in posts:
            text = f"{post.get('title', '')} {post.get('summary', '')}".lower()
            
            # Check if any keyword is in the text
            if any(keyword in text for keyword in keywords):
                filtered.append(post)
                continue
            
            # Include posts from late 2024 or 2025 (likely re:Invent related)
            try:
                post_date = datetime.strptime(post.get('date', ''), '%Y-%m-%d')
                if post_date.year >= 2024 and post_date.month >= 11:
                    filtered.append(post)
            except:
                pass
        
        return filtered if filtered else posts  # Return all if no matches found
    
    def save_json(self, posts: List[Dict], filename: str = None):
        """Save posts to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"reinvent_2025_updates_{timestamp}.json"
        
        filepath = self.output_dir / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    'collected_at': datetime.now().isoformat(),
                    'total_posts': len(posts),
                    'posts': posts
                }, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved JSON to: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error saving JSON: {str(e)}")
            return None
    
    def save_csv(self, posts: List[Dict], filename: str = None):
        """Save posts to CSV file"""
        if not posts:
            logger.warning("No posts to save to CSV")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"reinvent_2025_updates_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        try:
            # Define CSV columns
            fieldnames = ['title', 'date', 'summary', 'url', 'category', 'source', 'collected_at']
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
                writer.writeheader()
                writer.writerows(posts)
            
            logger.info(f"Saved CSV to: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error saving CSV: {str(e)}")
            return None
    
    def load_existing_data(self, filename: str) -> List[Dict]:
        """Load existing JSON data"""
        filepath = self.output_dir / filename
        
        if not filepath.exists():
            return []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('posts', [])
        except Exception as e:
            logger.error(f"Error loading existing data: {str(e)}")
            return []
    
    def deduplicate_posts(self, posts: List[Dict]) -> List[Dict]:
        """Remove duplicate posts based on URL and title"""
        seen = set()
        unique_posts = []
        
        for post in posts:
            key = (post.get('url', ''), post.get('title', ''))
            if key not in seen and key != ('', ''):
                seen.add(key)
                unique_posts.append(post)
        
        return unique_posts


def run_collection(output_dir: str = "data", save_formats: List[str] = None):
    """Run the collection process"""
    if save_formats is None:
        save_formats = ['json', 'csv']
    
    logger.info("="*60)
    logger.info("AWS re:Invent 2025 Updates Collector - Starting")
    logger.info("="*60)
    
    collector = AWSReInventCollector(output_dir=output_dir)
    
    # Collect posts
    posts = collector.collect_all()
    
    if not posts:
        logger.warning("No posts collected!")
        return None
    
    # Deduplicate
    posts = collector.deduplicate_posts(posts)
    logger.info(f"After deduplication: {len(posts)} unique posts")
    
    # Save in requested formats
    saved_files = {}
    
    if 'json' in save_formats:
        json_file = collector.save_json(posts, 'reinvent_2025_latest.json')
        if json_file:
            saved_files['json'] = json_file
    
    if 'csv' in save_formats:
        csv_file = collector.save_csv(posts, 'reinvent_2025_latest.csv')
        if csv_file:
            saved_files['csv'] = csv_file
    
    logger.info("="*60)
    logger.info("Collection completed successfully!")
    logger.info(f"Collected {len(posts)} updates")
    for format_type, filepath in saved_files.items():
        logger.info(f"  {format_type.upper()}: {filepath}")
    logger.info("="*60)
    
    return posts


def main():
    """Main entry point with CLI"""
    parser = argparse.ArgumentParser(
        description='Collect AWS re:Invent 2025 announcements and blog posts'
    )
    parser.add_argument(
        '--output-dir',
        default='data',
        help='Output directory for collected data (default: data)'
    )
    parser.add_argument(
        '--format',
        choices=['json', 'csv', 'both'],
        default='both',
        help='Output format (default: both)'
    )
    parser.add_argument(
        '--view',
        action='store_true',
        help='View the latest collected results'
    )
    
    args = parser.parse_args()
    
    if args.view:
        # View latest results
        collector = AWSReInventCollector(output_dir=args.output_dir)
        posts = collector.load_existing_data('reinvent_2025_latest.json')
        
        if not posts:
            print("No data found. Run collection first.")
            return
        
        print(f"\n{'='*80}")
        print(f"AWS re:Invent 2025 Updates - Latest Collection")
        print(f"{'='*80}")
        print(f"Total Updates: {len(posts)}\n")
        
        for i, post in enumerate(posts[:10], 1):  # Show first 10
            print(f"{i}. {post.get('title', 'No title')}")
            print(f"   Date: {post.get('date', 'Unknown')}")
            print(f"   Source: {post.get('source', 'Unknown')}")
            print(f"   URL: {post.get('url', 'N/A')}")
            if post.get('summary'):
                summary = post['summary'][:150] + '...' if len(post.get('summary', '')) > 150 else post.get('summary', '')
                print(f"   Summary: {summary}")
            print()
        
        if len(posts) > 10:
            print(f"... and {len(posts) - 10} more updates")
        
        print(f"{'='*80}\n")
    else:
        # Run collection
        formats = ['json', 'csv'] if args.format == 'both' else [args.format]
        run_collection(output_dir=args.output_dir, save_formats=formats)


if __name__ == '__main__':
    main()
