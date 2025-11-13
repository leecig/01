#!/usr/bin/env python3
"""
Browsing History Analysis Script

Example script showing how to analyze exported browsing history data.
"""

import json
from datetime import datetime
from collections import Counter, defaultdict
import re


def load_history(filename='chrome_history.json'):
    """Load history from JSON file."""
    with open(filename, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data


def analyze_by_hour(history_data):
    """Analyze browsing activity by hour of day."""
    print("\n⏰ Browsing Activity by Hour")
    print("=" * 60)

    hour_counts = defaultdict(int)

    for entry in history_data['history']:
        if entry['visit_time']:
            dt = datetime.fromisoformat(entry['visit_time'])
            hour_counts[dt.hour] += 1

    # Print bar chart
    max_count = max(hour_counts.values()) if hour_counts else 1

    for hour in range(24):
        count = hour_counts.get(hour, 0)
        bar_length = int((count / max_count) * 50)
        bar = '█' * bar_length
        print(f"  {hour:02d}:00  {count:5,} {bar}")


def analyze_by_day_of_week(history_data):
    """Analyze browsing activity by day of week."""
    print("\n📅 Browsing Activity by Day of Week")
    print("=" * 60)

    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    day_counts = defaultdict(int)

    for entry in history_data['history']:
        if entry['visit_time']:
            dt = datetime.fromisoformat(entry['visit_time'])
            day_counts[dt.weekday()] += 1

    max_count = max(day_counts.values()) if day_counts else 1

    for i, day in enumerate(days):
        count = day_counts.get(i, 0)
        bar_length = int((count / max_count) * 40)
        bar = '█' * bar_length
        print(f"  {day:12} {count:5,} {bar}")


def find_most_visited_sites(history_data, limit=20):
    """Find most frequently visited websites."""
    print(f"\n🌐 Top {limit} Most Visited Websites")
    print("=" * 60)

    domain_counts = Counter()

    for entry in history_data['history']:
        url = entry['url']
        # Extract domain
        match = re.search(r'https?://([^/]+)', url)
        if match:
            domain = match.group(1)
            # Remove www. prefix
            domain = domain.replace('www.', '')
            domain_counts[domain] += 1

    for i, (domain, count) in enumerate(domain_counts.most_common(limit), 1):
        print(f"  {i:2}. {count:5,}  {domain}")


def find_longest_sessions(history_data, limit=10):
    """Find longest browsing sessions."""
    print(f"\n⏱️  Top {limit} Longest Page Views")
    print("=" * 60)

    # Sort by duration
    sorted_entries = sorted(
        [e for e in history_data['history'] if e.get('duration_seconds', 0) > 0],
        key=lambda x: x['duration_seconds'],
        reverse=True
    )

    for i, entry in enumerate(sorted_entries[:limit], 1):
        duration = entry['duration_seconds']
        minutes = int(duration / 60)
        seconds = int(duration % 60)
        title = entry['title'][:50]
        print(f"  {i:2}. {minutes:3}m {seconds:2}s - {title}")


def search_history(history_data, search_term):
    """Search history for specific term."""
    print(f"\n🔍 Search Results for: '{search_term}'")
    print("=" * 60)

    results = []

    search_lower = search_term.lower()

    for entry in history_data['history']:
        title = entry['title'].lower()
        url = entry['url'].lower()

        if search_lower in title or search_lower in url:
            results.append(entry)

    print(f"\nFound {len(results)} matching entries:\n")

    for i, entry in enumerate(results[:20], 1):  # Show first 20
        title = entry['title'][:60]
        date = entry.get('date', 'Unknown')
        time = entry.get('time', 'Unknown')
        print(f"  {i:2}. [{date} {time}] {title}")
        print(f"      {entry['url'][:80]}")
        print()

    if len(results) > 20:
        print(f"  ... and {len(results) - 20} more results")


def analyze_search_queries(history_data):
    """Extract and analyze search queries."""
    print("\n🔎 Search Query Analysis")
    print("=" * 60)

    google_searches = []
    other_searches = []

    for entry in history_data['history']:
        url = entry['url']

        # Google searches
        if 'google.com/search' in url or 'google.com/url' in url:
            query_match = re.search(r'[?&]q=([^&]+)', url)
            if query_match:
                query = query_match.group(1).replace('+', ' ')
                google_searches.append(query)

        # DuckDuckGo
        elif 'duckduckgo.com' in url:
            query_match = re.search(r'[?&]q=([^&]+)', url)
            if query_match:
                query = query_match.group(1).replace('+', ' ')
                other_searches.append(query)

        # Bing
        elif 'bing.com/search' in url:
            query_match = re.search(r'[?&]q=([^&]+)', url)
            if query_match:
                query = query_match.group(1).replace('+', ' ')
                other_searches.append(query)

    print(f"\nTotal search queries found: {len(google_searches) + len(other_searches)}")
    print(f"  Google: {len(google_searches)}")
    print(f"  Other:  {len(other_searches)}")

    if google_searches:
        print(f"\n📝 Recent Google Searches (last 10):")
        for i, query in enumerate(google_searches[:10], 1):
            print(f"  {i:2}. {query[:70]}")


def generate_report(filename='chrome_history.json'):
    """Generate comprehensive browsing history report."""
    print("=" * 60)
    print("📊 BROWSING HISTORY ANALYSIS REPORT")
    print("=" * 60)

    data = load_history(filename)

    print(f"\n📈 Overview:")
    print(f"  Browser: {data['metadata']['browser']}")
    print(f"  System:  {data['metadata']['system']}")
    print(f"  Total entries: {data['metadata']['total_entries']:,}")
    print(f"  Exported: {data['metadata']['exported_at']}")

    # Run analyses
    analyze_by_hour(data)
    analyze_by_day_of_week(data)
    find_most_visited_sites(data, limit=20)
    find_longest_sessions(data, limit=10)
    analyze_search_queries(data)

    print("\n" + "=" * 60)
    print("✓ Analysis Complete!")
    print("=" * 60)


def interactive_mode(filename='chrome_history.json'):
    """Interactive analysis mode."""
    data = load_history(filename)

    print("\n" + "=" * 60)
    print("🔍 Interactive History Analysis")
    print("=" * 60)
    print("\nCommands:")
    print("  search <term>  - Search for specific term")
    print("  hour          - Show activity by hour")
    print("  day           - Show activity by day of week")
    print("  sites         - Show most visited sites")
    print("  sessions      - Show longest page views")
    print("  queries       - Analyze search queries")
    print("  report        - Generate full report")
    print("  quit          - Exit")
    print()

    while True:
        try:
            command = input("📊 > ").strip().lower()

            if not command:
                continue

            if command == 'quit' or command == 'exit':
                print("Goodbye!")
                break
            elif command == 'hour':
                analyze_by_hour(data)
            elif command == 'day':
                analyze_by_day_of_week(data)
            elif command == 'sites':
                find_most_visited_sites(data, limit=20)
            elif command == 'sessions':
                find_longest_sessions(data, limit=10)
            elif command == 'queries':
                analyze_search_queries(data)
            elif command == 'report':
                generate_report(filename)
            elif command.startswith('search '):
                search_term = command[7:].strip()
                if search_term:
                    search_history(data, search_term)
                else:
                    print("Please provide a search term")
            else:
                print(f"Unknown command: {command}")
                print("Type 'help' to see available commands")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


def main():
    """Main entry point."""
    import sys

    if len(sys.argv) > 1:
        command = sys.argv[1].lower()

        if command == 'report':
            generate_report()
        elif command == 'interactive':
            interactive_mode()
        elif command == 'search' and len(sys.argv) > 2:
            data = load_history()
            search_history(data, ' '.join(sys.argv[2:]))
        else:
            print("Usage:")
            print("  python analyze_history.py report       - Generate full report")
            print("  python analyze_history.py interactive  - Interactive mode")
            print("  python analyze_history.py search <term> - Search for term")
    else:
        # Default: generate report
        try:
            generate_report()
        except FileNotFoundError:
            print("❌ Error: chrome_history.json not found")
            print("\nPlease run chrome_history_reader.py first to export your history:")
            print("  python chrome_history_reader.py")


if __name__ == '__main__':
    main()
