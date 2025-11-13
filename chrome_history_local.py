#!/usr/bin/env python3
"""
Local Chrome History Retriever
Retrieves browsing history directly from Chrome's local SQLite database.
No OAuth required - works with local Chrome installation.
"""

import os
import sqlite3
import shutil
import json
import csv
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
import platform


class ChromeHistoryRetriever:
    """Retrieves browsing history from local Chrome database."""
    
    # Chrome history database paths for different operating systems
    CHROME_PATHS = {
        'Linux': Path.home() / '.config/google-chrome/Default/History',
        'Darwin': Path.home() / 'Library/Application Support/Google/Chrome/Default/History',
        'Windows': Path(os.getenv('LOCALAPPDATA', '')) / 'Google/Chrome/User Data/Default/History'
    }
    
    def __init__(self, custom_path: Optional[str] = None):
        """
        Initialize the Chrome history retriever.
        
        Args:
            custom_path: Optional custom path to Chrome History database
        """
        self.history_db_path = Path(custom_path) if custom_path else self._get_default_path()
        self.temp_db_path = Path('chrome_history_temp.db')
        
    def _get_default_path(self) -> Path:
        """Get the default Chrome history database path for current OS."""
        system = platform.system()
        path = self.CHROME_PATHS.get(system)
        
        if not path:
            raise OSError(f"Unsupported operating system: {system}")
        
        return path
    
    def _copy_database(self) -> bool:
        """
        Copy Chrome history database to temporary location.
        Chrome locks the database when running, so we need a copy.
        
        Returns:
            True if successful, False otherwise
        """
        if not self.history_db_path.exists():
            print(f"Chrome history database not found at: {self.history_db_path}")
            print("\nPossible reasons:")
            print("1. Chrome is not installed")
            print("2. Chrome profile is in a different location")
            print("3. You're using a different browser (Chromium, Brave, Edge, etc.)")
            print("\nFor other Chromium browsers, use custom_path parameter.")
            return False
        
        try:
            # Remove old temp file if exists
            if self.temp_db_path.exists():
                self.temp_db_path.unlink()
            
            # Copy database
            shutil.copy2(self.history_db_path, self.temp_db_path)
            return True
            
        except PermissionError:
            print("Permission denied. Make sure Chrome is closed and try again.")
            return False
        except Exception as e:
            print(f"Error copying database: {e}")
            return False
    
    def _chrome_timestamp_to_datetime(self, chrome_timestamp: int) -> datetime:
        """
        Convert Chrome timestamp to Python datetime.
        Chrome uses microseconds since 1601-01-01.
        
        Args:
            chrome_timestamp: Chrome timestamp in microseconds
            
        Returns:
            Python datetime object
        """
        # Chrome epoch starts at 1601-01-01
        epoch_start = datetime(1601, 1, 1)
        delta = timedelta(microseconds=chrome_timestamp)
        return epoch_start + delta
    
    def get_history(self, 
                   limit: Optional[int] = None,
                   start_date: Optional[datetime] = None,
                   end_date: Optional[datetime] = None,
                   search_term: Optional[str] = None) -> List[Dict]:
        """
        Retrieve browsing history from Chrome database.
        
        Args:
            limit: Maximum number of results to return
            start_date: Filter results after this date
            end_date: Filter results before this date
            search_term: Filter results containing this term in URL or title
            
        Returns:
            List of history items with metadata
        """
        # Copy database
        if not self._copy_database():
            return []
        
        history_items = []
        
        try:
            # Connect to database
            conn = sqlite3.connect(self.temp_db_path)
            cursor = conn.cursor()
            
            # Build query
            query = """
                SELECT 
                    urls.id,
                    urls.url,
                    urls.title,
                    urls.visit_count,
                    urls.typed_count,
                    urls.last_visit_time,
                    visits.visit_time,
                    visits.visit_duration,
                    visits.transition
                FROM urls
                LEFT JOIN visits ON urls.id = visits.url
                WHERE 1=1
            """
            
            params = []
            
            # Add filters
            if start_date:
                chrome_start = int((start_date - datetime(1601, 1, 1)).total_seconds() * 1000000)
                query += " AND visits.visit_time >= ?"
                params.append(chrome_start)
            
            if end_date:
                chrome_end = int((end_date - datetime(1601, 1, 1)).total_seconds() * 1000000)
                query += " AND visits.visit_time <= ?"
                params.append(chrome_end)
            
            if search_term:
                query += " AND (urls.url LIKE ? OR urls.title LIKE ?)"
                params.extend([f'%{search_term}%', f'%{search_term}%'])
            
            query += " ORDER BY visits.visit_time DESC"
            
            if limit:
                query += f" LIMIT {limit}"
            
            # Execute query
            cursor.execute(query, params)
            
            # Process results
            for row in cursor.fetchall():
                url_id, url, title, visit_count, typed_count, last_visit_time, visit_time, visit_duration, transition = row
                
                if visit_time:
                    dt = self._chrome_timestamp_to_datetime(visit_time)
                    
                    item = {
                        'id': url_id,
                        'url': url,
                        'title': title or 'No Title',
                        'visit_count': visit_count,
                        'typed_count': typed_count,
                        'visit_time': visit_time,
                        'timestamp': dt.isoformat(),
                        'date': dt.strftime('%Y-%m-%d'),
                        'time': dt.strftime('%H:%M:%S'),
                        'datetime': dt,
                        'visit_duration_seconds': visit_duration / 1000000 if visit_duration else 0,
                        'transition_type': self._get_transition_type(transition) if transition else 'unknown'
                    }
                    
                    history_items.append(item)
            
            conn.close()
            
            print(f"Retrieved {len(history_items)} history items")
            return history_items
            
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return []
        except Exception as e:
            print(f"Error retrieving history: {e}")
            return []
        finally:
            # Clean up temp database
            if self.temp_db_path.exists():
                try:
                    self.temp_db_path.unlink()
                except:
                    pass
    
    def _get_transition_type(self, transition: int) -> str:
        """
        Convert Chrome transition type code to readable string.
        
        Args:
            transition: Chrome transition type code
            
        Returns:
            Human-readable transition type
        """
        # Chrome transition types (core types)
        core_type = transition & 0xFF
        
        transition_types = {
            0: 'link',           # User clicked a link
            1: 'typed',          # User typed URL in address bar
            2: 'auto_bookmark',  # User clicked a bookmark
            3: 'auto_subframe',  # Subframe navigation
            4: 'manual_subframe',
            5: 'generated',      # Start page or similar
            6: 'auto_toplevel',  # Page loaded automatically
            7: 'form_submit',    # User submitted a form
            8: 'reload',         # User reloaded the page
            9: 'keyword',        # URL generated from keyword
            10: 'keyword_generated'
        }
        
        return transition_types.get(core_type, f'unknown({core_type})')
    
    def get_top_sites(self, limit: int = 20) -> List[Dict]:
        """
        Get most visited sites.
        
        Args:
            limit: Number of top sites to return
            
        Returns:
            List of top sites with visit counts
        """
        if not self._copy_database():
            return []
        
        try:
            conn = sqlite3.connect(self.temp_db_path)
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    url,
                    title,
                    visit_count,
                    typed_count,
                    last_visit_time
                FROM urls
                WHERE visit_count > 0
                ORDER BY visit_count DESC
                LIMIT ?
            """
            
            cursor.execute(query, (limit,))
            
            top_sites = []
            for row in cursor.fetchall():
                url, title, visit_count, typed_count, last_visit_time = row
                
                if last_visit_time:
                    dt = self._chrome_timestamp_to_datetime(last_visit_time)
                    last_visit = dt.isoformat()
                else:
                    last_visit = None
                
                top_sites.append({
                    'url': url,
                    'title': title or 'No Title',
                    'visit_count': visit_count,
                    'typed_count': typed_count,
                    'last_visit': last_visit
                })
            
            conn.close()
            return top_sites
            
        except Exception as e:
            print(f"Error getting top sites: {e}")
            return []
        finally:
            if self.temp_db_path.exists():
                try:
                    self.temp_db_path.unlink()
                except:
                    pass
    
    def export_to_json(self, history_items: List[Dict], filename: str = 'chrome_history.json'):
        """Export history to JSON file."""
        export_items = []
        for item in history_items:
            export_item = item.copy()
            if 'datetime' in export_item:
                del export_item['datetime']
            export_items.append(export_item)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_items, f, indent=2, ensure_ascii=False)
        
        print(f"History exported to {filename}")
    
    def export_to_csv(self, history_items: List[Dict], filename: str = 'chrome_history.csv'):
        """Export history to CSV file."""
        if not history_items:
            print("No history items to export")
            return
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['timestamp', 'date', 'time', 'url', 'title', 'visit_count', 
                         'typed_count', 'visit_duration_seconds', 'transition_type']
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            
            writer.writeheader()
            for item in history_items:
                writer.writerow({k: v for k, v in item.items() if k in fieldnames})
        
        print(f"History exported to {filename}")
    
    def print_summary(self, history_items: List[Dict]):
        """Print a summary of the retrieved history."""
        if not history_items:
            print("No history items found")
            return
        
        print(f"\n{'='*80}")
        print(f"CHROME HISTORY SUMMARY")
        print(f"{'='*80}")
        print(f"Total items: {len(history_items)}")
        
        # Date range
        if history_items:
            dates = [item['datetime'] for item in history_items if 'datetime' in item]
            if dates:
                print(f"Date range: {min(dates).strftime('%Y-%m-%d')} to {max(dates).strftime('%Y-%m-%d')}")
        
        # Transition types
        transitions = {}
        for item in history_items:
            trans = item.get('transition_type', 'unknown')
            transitions[trans] = transitions.get(trans, 0) + 1
        
        print(f"\nBy Navigation Type:")
        for trans, count in sorted(transitions.items(), key=lambda x: x[1], reverse=True):
            print(f"  {trans}: {count}")
        
        # Recent items
        print(f"\nMost Recent Items:")
        for i, item in enumerate(history_items[:10], 1):
            print(f"\n{i}. {item.get('title', 'Unknown')}")
            print(f"   URL: {item.get('url', 'N/A')}")
            print(f"   Time: {item.get('timestamp', 'N/A')}")
            print(f"   Type: {item.get('transition_type', 'N/A')}")
            if item.get('visit_duration_seconds', 0) > 0:
                print(f"   Duration: {item['visit_duration_seconds']:.1f} seconds")


def main():
    """Main function."""
    print("="*80)
    print("Chrome Local History Retriever")
    print("="*80)
    print()
    print("⚠️  IMPORTANT: Close Chrome before running this script!")
    print()
    
    # Check if user wants to continue
    response = input("Is Chrome closed? (yes/no): ").strip().lower()
    if response not in ['yes', 'y']:
        print("Please close Chrome and run the script again.")
        return
    
    # Initialize retriever
    retriever = ChromeHistoryRetriever()
    
    print(f"\nChrome history database: {retriever.history_db_path}")
    
    # Get user preferences
    print("\nRetrieval Options:")
    print("-" * 40)
    
    try:
        limit_input = input("How many items to retrieve? (default: 1000, 'all' for everything): ").strip()
        limit = None if limit_input.lower() == 'all' else (int(limit_input) if limit_input else 1000)
    except ValueError:
        limit = 1000
    
    search_term = input("Filter by search term (leave empty for all): ").strip() or None
    
    # Retrieve history
    print("\nRetrieving history...")
    history_items = retriever.get_history(limit=limit, search_term=search_term)
    
    if not history_items:
        print("\nNo history items found or error occurred.")
        return
    
    # Display summary
    retriever.print_summary(history_items)
    
    # Get top sites
    print("\n" + "="*80)
    print("TOP VISITED SITES")
    print("="*80)
    top_sites = retriever.get_top_sites(limit=10)
    for i, site in enumerate(top_sites, 1):
        print(f"\n{i}. {site['title']}")
        print(f"   URL: {site['url']}")
        print(f"   Visits: {site['visit_count']} (typed: {site['typed_count']})")
        print(f"   Last visit: {site['last_visit']}")
    
    # Export options
    print("\n" + "="*80)
    print("Export Options")
    print("-" * 40)
    
    export_choice = input("\nExport to file? (json/csv/both/no) [default: json]: ").strip().lower()
    
    if not export_choice or export_choice == 'json':
        retriever.export_to_json(history_items)
    elif export_choice == 'csv':
        retriever.export_to_csv(history_items)
    elif export_choice == 'both':
        retriever.export_to_json(history_items)
        retriever.export_to_csv(history_items)
    
    print("\n" + "="*80)
    print("Done!")
    print("="*80)


if __name__ == '__main__':
    main()
