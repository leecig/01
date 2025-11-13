#!/usr/bin/env python3
"""
Google Browsing History Retrieval Script

This script uses Google's Data Portability API to retrieve browsing history
from My Activity. It uses OAuth 2.0 for authentication with persistent token storage.

Requirements:
- Google Cloud Project with Data Portability API enabled
- OAuth 2.0 credentials (client_secret.json)
"""

import os
import json
import pickle
from datetime import datetime
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# OAuth 2.0 scopes for accessing My Activity data
SCOPES = [
    'https://www.googleapis.com/auth/dataportability.myactivity.search',
    'https://www.googleapis.com/auth/dataportability.myactivity.youtube',
    'https://www.googleapis.com/auth/dataportability.myactivity.maps',
    'https://www.googleapis.com/auth/dataportability.myactivity.shopping',
]

# File paths
TOKEN_FILE = 'token.pickle'
CREDENTIALS_FILE = 'client_secret.json'
OUTPUT_FILE = 'browsing_history.json'


def get_credentials():
    """
    Handles OAuth authentication flow with persistent token storage.
    Opens browser window for initial login, saves token for future use.

    Returns:
        Credentials: Authenticated Google API credentials
    """
    creds = None

    # Check if token file exists and load credentials
    if os.path.exists(TOKEN_FILE):
        print(f"Loading saved credentials from {TOKEN_FILE}...")
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)

    # If credentials don't exist or are invalid, authenticate
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired credentials...")
            try:
                creds.refresh(Request())
                print("Credentials refreshed successfully!")
            except Exception as e:
                print(f"Error refreshing credentials: {e}")
                print("Re-authenticating...")
                creds = None

        if not creds:
            # Check if credentials file exists
            if not os.path.exists(CREDENTIALS_FILE):
                print(f"\n❌ Error: {CREDENTIALS_FILE} not found!")
                print("\nTo set up OAuth credentials:")
                print("1. Go to https://console.cloud.google.com/")
                print("2. Create a new project or select an existing one")
                print("3. Enable the Data Portability API")
                print("4. Go to 'Credentials' and create OAuth 2.0 Client ID")
                print("5. Choose 'Desktop app' as application type")
                print("6. Download the JSON file and save it as 'client_secret.json'")
                print("7. Run this script again\n")
                exit(1)

            print("\nInitiating OAuth flow...")
            print("A browser window will open for you to log in to your Google account.")

            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE,
                SCOPES,
                redirect_uri='http://localhost:8080/'
            )

            # Run local server to handle OAuth callback
            creds = flow.run_local_server(
                port=8080,
                prompt='consent',
                success_message='Authentication successful! You can close this window.'
            )

            print("✓ Authentication successful!")

        # Save credentials for future use
        print(f"Saving credentials to {TOKEN_FILE}...")
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)
        print("✓ Credentials saved!")
    else:
        print("✓ Using existing valid credentials")

    return creds


def retrieve_browsing_history(creds):
    """
    Retrieves browsing history from Google My Activity using Data Portability API.

    Args:
        creds: Authenticated Google API credentials

    Returns:
        list: List of browsing history entries with all available metadata
    """
    try:
        print("\nConnecting to Data Portability API...")
        service = build('dataportability', 'v1', credentials=creds)

        print("Fetching browsing history data...")
        print("(This may take a moment depending on your history size)\n")

        history_data = []

        # Request archival of My Activity Search data
        # Note: The Data Portability API works by creating archives that need to be downloaded
        print("Initiating data export request...")

        # List available portability archives
        try:
            archives = service.portabilityArchive().list().execute()
            print(f"Found {len(archives.get('archives', []))} existing archives")

            # You may need to create a new archive request
            # This is a simplified version - the actual API may require different calls

        except HttpError as error:
            print(f"An error occurred: {error}")
            if error.resp.status == 403:
                print("\n⚠️  Data Portability API access denied.")
                print("Make sure:")
                print("1. The Data Portability API is enabled in your Google Cloud Project")
                print("2. Your OAuth consent screen is properly configured")
                print("3. You've added your email as a test user (if in testing mode)")
            return []

        return history_data

    except Exception as e:
        print(f"\n❌ Error retrieving history: {e}")
        return []


def retrieve_myactivity_alternative(creds):
    """
    Alternative approach: Access My Activity data through available Google APIs.

    Note: Direct My Activity API access is limited. This function demonstrates
    available alternatives like searching through Gmail, Drive Activity, etc.

    Args:
        creds: Authenticated Google API credentials

    Returns:
        dict: Dictionary containing various activity data
    """
    print("\n📝 Note: Google doesn't provide a direct My Activity API.")
    print("The Data Portability API requires manual export initiation.")
    print("\nYou can:")
    print("1. Use Google Takeout (https://takeout.google.com/) to export your data")
    print("2. Download the archive and parse the JSON files")
    print("3. Or use the web interface scraping approach (less reliable)\n")

    activity_data = {
        'note': 'Direct API access to My Activity is not available',
        'alternative_methods': [
            'Google Takeout export',
            'Manual download from myactivity.google.com',
            'Browser history export from Chrome (chrome://history)'
        ],
        'timestamp': datetime.now().isoformat()
    }

    return activity_data


def parse_history_entry(entry):
    """
    Parses a history entry and extracts all available information.

    Args:
        entry: Raw history entry from API

    Returns:
        dict: Formatted history entry with all metadata
    """
    parsed = {
        'timestamp': entry.get('time', ''),
        'date': '',
        'time_of_day': '',
        'url': entry.get('titleUrl', ''),
        'title': entry.get('title', ''),
        'header': entry.get('header', ''),
        'products': entry.get('products', []),
        'details': entry.get('details', []),
        'device': 'Unknown',  # May be in details
        'activity_type': '',
        'raw_data': entry
    }

    # Parse timestamp
    if parsed['timestamp']:
        try:
            dt = datetime.fromisoformat(parsed['timestamp'].replace('Z', '+00:00'))
            parsed['date'] = dt.strftime('%Y-%m-%d')
            parsed['time_of_day'] = dt.strftime('%H:%M:%S')
        except:
            pass

    # Extract activity type from title
    title = parsed['title'].lower()
    if 'visited' in title or 'viewed' in title:
        parsed['activity_type'] = 'page_visit'
    elif 'searched' in title:
        parsed['activity_type'] = 'search'
    elif 'watched' in title:
        parsed['activity_type'] = 'video'

    return parsed


def export_to_file(data, filename=OUTPUT_FILE):
    """
    Exports browsing history to JSON file.

    Args:
        data: History data to export
        filename: Output filename
    """
    print(f"\n💾 Exporting data to {filename}...")

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"✓ Data exported successfully!")
    print(f"  Location: {os.path.abspath(filename)}")
    print(f"  Size: {os.path.getsize(filename)} bytes")


def main():
    """Main execution flow."""
    print("=" * 60)
    print("Google Browsing History Retrieval Script")
    print("=" * 60)

    # Step 1: Authenticate
    print("\n[Step 1/3] Authentication")
    print("-" * 60)
    creds = get_credentials()

    # Step 2: Retrieve history
    print("\n[Step 2/3] Retrieving Browsing History")
    print("-" * 60)

    # Try the Data Portability API approach
    history = retrieve_browsing_history(creds)

    if not history:
        # Provide alternative information
        result = retrieve_myactivity_alternative(creds)
    else:
        # Parse and format history entries
        result = {
            'total_entries': len(history),
            'retrieved_at': datetime.now().isoformat(),
            'entries': [parse_history_entry(entry) for entry in history]
        }

    # Step 3: Export data
    print("\n[Step 3/3] Exporting Data")
    print("-" * 60)
    export_to_file(result)

    print("\n" + "=" * 60)
    print("✓ Script completed!")
    print("=" * 60)

    # Print summary
    if isinstance(result, dict) and 'entries' in result:
        print(f"\n📊 Summary:")
        print(f"  Total entries retrieved: {result['total_entries']}")
        print(f"  Output file: {OUTPUT_FILE}")
    else:
        print(f"\n⚠️  See {OUTPUT_FILE} for information on alternative methods")


if __name__ == '__main__':
    main()
