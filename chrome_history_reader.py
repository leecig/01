#!/usr/bin/env python3
"""
Chrome Browser History Reader

This script directly reads Chrome's local history database and exports it to JSON.
This is a more practical approach since Google doesn't provide a direct API for
My Activity browsing history.

Works with:
- Google Chrome
- Chromium
- Microsoft Edge (Chromium-based)
- Brave Browser

No OAuth needed - reads from local SQLite database.
"""

import os
import sqlite3
import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path
import platform


class ChromeHistoryReader:
    """Reads and exports Chrome browsing history from local database."""

    # Chrome history database locations by platform
    CHROME_PATHS = {
        'Windows': {
            'Chrome': os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\User Data\Default\History'),
            'Edge': os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\History'),
            'Brave': os.path.expandvars(r'%LOCALAPPDATA%\BraveSoftware\Brave-Browser\User Data\Default\History'),
        },
        'Darwin': {  # macOS
            'Chrome': os.path.expanduser('~/Library/Application Support/Google/Chrome/Default/History'),
            'Edge': os.path.expanduser('~/Library/Application Support/Microsoft Edge/Default/History'),
            'Brave': os.path.expanduser('~/Library/Application Support/BraveSoftware/Brave-Browser/Default/History'),
        },
        'Linux': {
            'Chrome': os.path.expanduser('~/.config/google-chrome/Default/History'),
            'Chromium': os.path.expanduser('~/.config/chromium/Default/History'),
            'Brave': os.path.expanduser('~/.config/BraveSoftware/Brave-Browser/Default/History'),
        }
    }

    def __init__(self):
        self.system = platform.system()
        self.history_db_path = None
        self.browser_name = None

    def find_history_database(self):
        """
        Automatically locate Chrome history database on the system.

        Returns:
            tuple: (path_to_database, browser_name) or (None, None) if not found
        """
        print(f"Detecting system: {self.system}")
        print("Searching for browser history databases...\n")

        if self.system not in self.CHROME_PATHS:
            print(f"⚠️  Unsupported operating system: {self.system}")
            return None, None

        browser_paths = self.CHROME_PATHS[self.system]

        for browser, path in browser_paths.items():
            if os.path.exists(path):
                print(f"✓ Found {browser} history database")
                print(f"  Location: {path}\n")
                return path, browser

        print("❌ No Chrome-based browser history found")
        print("\nSearched locations:")
        for browser, path in browser_paths.items():
            print(f"  {browser}: {path}")

        return None, None

    def copy_database(self, source_path):
        """
        Creates a temporary copy of the database to avoid locking issues.

        Args:
            source_path: Path to original History database

        Returns:
            str: Path to temporary copy
        """
        temp_path = 'temp_history.db'

        try:
            shutil.copy2(source_path, temp_path)
            return temp_path
        except Exception as e:
            print(f"❌ Error copying database: {e}")
            print("\n💡 Tip: Close your browser and try again")
            return None

    def chrome_timestamp_to_datetime(self, chrome_timestamp):
        """
        Converts Chrome timestamp (microseconds since 1601-01-01) to datetime.

        Args:
            chrome_timestamp: Chrome's internal timestamp format

        Returns:
            datetime: Converted datetime object
        """
        # Chrome timestamps are in microseconds since 1601-01-01
        epoch_start = datetime(1601, 1, 1)
        delta = timedelta(microseconds=chrome_timestamp)
        return epoch_start + delta

    def read_history(self, db_path):
        """
        Reads browsing history from Chrome database.

        Args:
            db_path: Path to History database

        Returns:
            list: List of history entries with metadata
        """
        print("Reading history from database...")

        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            # Query to get comprehensive history data
            query = """
            SELECT
                urls.id,
                urls.url,
                urls.title,
                urls.visit_count,
                urls.typed_count,
                urls.last_visit_time,
                urls.hidden,
                visits.visit_time,
                visits.visit_duration,
                visits.transition
            FROM urls
            LEFT JOIN visits ON urls.id = visits.url
            ORDER BY visits.visit_time DESC
            """

            cursor.execute(query)
            rows = cursor.fetchall()

            history_entries = []

            for row in rows:
                url_id, url, title, visit_count, typed_count, last_visit_time, hidden, visit_time, duration, transition = row

                # Convert Chrome timestamp to readable datetime
                if visit_time:
                    dt = self.chrome_timestamp_to_datetime(visit_time)
                else:
                    dt = self.chrome_timestamp_to_datetime(last_visit_time) if last_visit_time else None

                # Parse transition type
                transition_type = self.parse_transition_type(transition) if transition else 'unknown'

                entry = {
                    'id': url_id,
                    'url': url,
                    'title': title or 'No Title',
                    'visit_count': visit_count,
                    'typed_count': typed_count,
                    'visit_time': dt.isoformat() if dt else None,
                    'date': dt.strftime('%Y-%m-%d') if dt else None,
                    'time': dt.strftime('%H:%M:%S') if dt else None,
                    'duration_seconds': duration / 1000000 if duration else 0,  # Convert microseconds to seconds
                    'transition_type': transition_type,
                    'was_typed': typed_count > 0,
                    'is_hidden': hidden == 1
                }

                history_entries.append(entry)

            conn.close()

            print(f"✓ Successfully read {len(history_entries)} history entries\n")
            return history_entries

        except sqlite3.Error as e:
            print(f"❌ Database error: {e}")
            return []
        except Exception as e:
            print(f"❌ Error reading history: {e}")
            return []

    def parse_transition_type(self, transition):
        """
        Parses Chrome's transition type codes.

        Args:
            transition: Chrome transition integer

        Returns:
            str: Human-readable transition type
        """
        # Chrome uses bit flags for transitions
        # Core types are in the lower bits
        core_type = transition & 0xFF

        transition_types = {
            0: 'link',           # User clicked a link
            1: 'typed',          # User typed URL in omnibox
            2: 'auto_bookmark',  # User clicked bookmark
            3: 'auto_subframe',  # Subframe navigation
            4: 'manual_subframe',
            5: 'generated',      # Generated (e.g., start page)
            6: 'auto_toplevel',  # Toplevel navigation
            7: 'form_submit',    # User submitted a form
            8: 'reload',         # User reloaded the page
            9: 'keyword',        # Keyword search
            10: 'keyword_generated'
        }

        return transition_types.get(core_type, f'unknown({core_type})')

    def export_to_json(self, history_data, output_file='chrome_history.json'):
        """
        Exports history data to JSON file.

        Args:
            history_data: List of history entries
            output_file: Output filename
        """
        print(f"Exporting to {output_file}...")

        export_data = {
            'metadata': {
                'browser': self.browser_name,
                'system': self.system,
                'exported_at': datetime.now().isoformat(),
                'total_entries': len(history_data)
            },
            'history': history_data
        }

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)

        file_size = os.path.getsize(output_file)
        print(f"✓ Export complete!")
        print(f"  Location: {os.path.abspath(output_file)}")
        print(f"  Size: {file_size:,} bytes")
        print(f"  Entries: {len(history_data):,}")

    def export_to_csv(self, history_data, output_file='chrome_history.csv'):
        """
        Exports history data to CSV file.

        Args:
            history_data: List of history entries
            output_file: Output filename
        """
        import csv

        print(f"\nExporting to CSV: {output_file}...")

        if not history_data:
            print("No data to export")
            return

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            # Get all unique keys from entries
            fieldnames = list(history_data[0].keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()
            writer.writerows(history_data)

        print(f"✓ CSV export complete!")
        print(f"  Location: {os.path.abspath(output_file)}")

    def get_statistics(self, history_data):
        """
        Generates statistics about browsing history.

        Args:
            history_data: List of history entries

        Returns:
            dict: Statistics summary
        """
        if not history_data:
            return {}

        # Filter out None visit times
        valid_entries = [e for e in history_data if e['visit_time']]

        if not valid_entries:
            return {}

        dates = [datetime.fromisoformat(e['visit_time']) for e in valid_entries]
        domains = [e['url'].split('/')[2] if '/' in e['url'] else e['url'] for e in valid_entries]

        # Domain frequency
        from collections import Counter
        domain_counts = Counter(domains)

        stats = {
            'total_visits': len(valid_entries),
            'unique_urls': len(set(e['url'] for e in valid_entries)),
            'date_range': {
                'earliest': min(dates).isoformat() if dates else None,
                'latest': max(dates).isoformat() if dates else None
            },
            'top_domains': dict(domain_counts.most_common(10)),
            'typed_urls': sum(1 for e in valid_entries if e['was_typed']),
            'transition_types': dict(Counter(e['transition_type'] for e in valid_entries))
        }

        return stats

    def print_statistics(self, stats):
        """Pretty prints statistics."""
        if not stats:
            return

        print("\n" + "=" * 60)
        print("📊 Browsing History Statistics")
        print("=" * 60)

        print(f"\n📈 Overview:")
        print(f"  Total visits: {stats['total_visits']:,}")
        print(f"  Unique URLs: {stats['unique_urls']:,}")
        print(f"  Manually typed URLs: {stats['typed_urls']:,}")

        if stats['date_range']['earliest']:
            print(f"\n📅 Date Range:")
            earliest = datetime.fromisoformat(stats['date_range']['earliest'])
            latest = datetime.fromisoformat(stats['date_range']['latest'])
            print(f"  From: {earliest.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"  To:   {latest.strftime('%Y-%m-%d %H:%M:%S')}")

        print(f"\n🌐 Top 10 Most Visited Domains:")
        for domain, count in list(stats['top_domains'].items())[:10]:
            print(f"  {count:5,}  {domain}")

        print(f"\n🔄 Navigation Types:")
        for nav_type, count in sorted(stats['transition_types'].items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  {count:5,}  {nav_type}")

    def run(self, output_json='chrome_history.json', output_csv='chrome_history.csv', export_csv=True):
        """
        Main execution method.

        Args:
            output_json: JSON output filename
            output_csv: CSV output filename
            export_csv: Whether to export CSV in addition to JSON
        """
        print("=" * 60)
        print("Chrome Browser History Reader")
        print("=" * 60)
        print()

        # Find history database
        db_path, browser_name = self.find_history_database()

        if not db_path:
            return False

        self.browser_name = browser_name

        # Copy database to avoid locking
        print("Creating temporary database copy...")
        temp_db = self.copy_database(db_path)

        if not temp_db:
            return False

        print("✓ Temporary copy created\n")

        try:
            # Read history
            history_data = self.read_history(temp_db)

            if not history_data:
                print("No history data found")
                return False

            # Generate statistics
            stats = self.get_statistics(history_data)
            self.print_statistics(stats)

            # Export data
            print("\n" + "=" * 60)
            print("💾 Exporting Data")
            print("=" * 60)
            print()

            self.export_to_json(history_data, output_json)

            if export_csv:
                self.export_to_csv(history_data, output_csv)

            print("\n" + "=" * 60)
            print("✓ All operations completed successfully!")
            print("=" * 60)

            return True

        finally:
            # Clean up temporary database
            if os.path.exists(temp_db):
                os.remove(temp_db)
                print("\n🧹 Cleaned up temporary files")


def main():
    """Main entry point."""
    reader = ChromeHistoryReader()

    success = reader.run(
        output_json='chrome_history.json',
        output_csv='chrome_history.csv',
        export_csv=True
    )

    if success:
        print("\n✨ You can now analyze your browsing history!")
        print("   - JSON format: chrome_history.json")
        print("   - CSV format:  chrome_history.csv")
    else:
        print("\n⚠️  Failed to export browsing history")
        print("\nTroubleshooting:")
        print("1. Make sure Chrome (or a Chromium-based browser) is installed")
        print("2. Close your browser and try again")
        print("3. Check that you have read permissions for the history file")


if __name__ == '__main__':
    main()
