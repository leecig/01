#!/usr/bin/env python3
"""
Google Web History Retriever
Retrieves browsing history from Google My Activity using OAuth2 authentication.
"""

import os
import json
import pickle
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Scopes required for accessing Google My Activity
SCOPES = [
    'https://www.googleapis.com/auth/activity',
    'https://www.googleapis.com/auth/webhistory'
]

# File paths for storing credentials
TOKEN_FILE = 'token.pickle'
CREDENTIALS_FILE = 'credentials.json'


class GoogleHistoryRetriever:
    """Retrieves and manages Google browsing history."""
    
    def __init__(self, credentials_path: str = CREDENTIALS_FILE):
        """
        Initialize the history retriever.
        
        Args:
            credentials_path: Path to the OAuth2 credentials JSON file
        """
        self.credentials_path = credentials_path
        self.creds = None
        self.service = None
        
    def authenticate(self) -> bool:
        """
        Authenticate with Google using OAuth2.
        Opens browser window for first-time login, then saves credentials.
        
        Returns:
            True if authentication successful, False otherwise
        """
        # Check if we have saved credentials
        if os.path.exists(TOKEN_FILE):
            with open(TOKEN_FILE, 'rb') as token:
                self.creds = pickle.load(token)
        
        # If credentials are invalid or don't exist, get new ones
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                print("Refreshing expired credentials...")
                try:
                    self.creds.refresh(Request())
                except Exception as e:
                    print(f"Error refreshing credentials: {e}")
                    print("Re-authenticating...")
                    self.creds = None
            
            if not self.creds:
                if not os.path.exists(self.credentials_path):
                    print(f"\nERROR: Credentials file '{self.credentials_path}' not found!")
                    print("\nTo set up OAuth2 credentials:")
                    print("1. Go to https://console.cloud.google.com/")
                    print("2. Create a new project or select existing one")
                    print("3. Enable 'My Activity API' and 'Web History API'")
                    print("4. Go to 'Credentials' -> 'Create Credentials' -> 'OAuth client ID'")
                    print("5. Choose 'Desktop app' as application type")
                    print("6. Download the JSON file and save it as 'credentials.json'")
                    return False
                
                print("Opening browser for authentication...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, SCOPES)
                self.creds = flow.run_local_server(port=0)
                
                # Save credentials for future use
                with open(TOKEN_FILE, 'wb') as token:
                    pickle.dump(self.creds, token)
                print("Credentials saved successfully!")
        
        return True
    
    def get_history_via_myactivity(self, max_results: int = 1000) -> List[Dict]:
        """
        Retrieve browsing history from Google My Activity.
        
        Note: Google doesn't provide a direct API for Chrome history.
        This uses My Activity which tracks searches and visits across Google services.
        
        Args:
            max_results: Maximum number of results to retrieve
            
        Returns:
            List of history items with available metadata
        """
        if not self.creds:
            print("Not authenticated. Call authenticate() first.")
            return []
        
        history_items = []
        
        try:
            # Build the My Activity service
            service = build('myactivity', 'v1', credentials=self.creds)
            
            # Request activity data
            print(f"Fetching up to {max_results} history items...")
            
            request = service.activity().list(
                pageSize=min(max_results, 100)
            )
            
            page_count = 0
            while request is not None and len(history_items) < max_results:
                page_count += 1
                print(f"Fetching page {page_count}...")
                
                response = request.execute()
                
                if 'activities' in response:
                    for activity in response['activities']:
                        item = self._parse_activity_item(activity)
                        if item:
                            history_items.append(item)
                
                # Get next page
                request = service.activity().list_next(request, response)
                
                if len(history_items) >= max_results:
                    break
            
            print(f"Retrieved {len(history_items)} history items")
            return history_items[:max_results]
            
        except HttpError as error:
            print(f"An HTTP error occurred: {error}")
            if error.resp.status == 403:
                print("\nAPI access denied. Make sure you've enabled the My Activity API.")
                print("Visit: https://console.cloud.google.com/apis/library")
            return []
        except Exception as e:
            print(f"An error occurred: {e}")
            return []
    
    def _parse_activity_item(self, activity: Dict) -> Optional[Dict]:
        """
        Parse a My Activity item into a structured format.
        
        Args:
            activity: Raw activity item from API
            
        Returns:
            Parsed history item or None
        """
        try:
            item = {
                'timestamp': activity.get('time', ''),
                'title': activity.get('title', 'Unknown'),
                'url': None,
                'product': activity.get('header', {}).get('title', 'Unknown'),
                'device': None,
                'raw_data': activity
            }
            
            # Extract URL if available
            if 'titleUrl' in activity:
                item['url'] = activity['titleUrl']
            elif 'details' in activity:
                for detail in activity['details']:
                    if detail.get('name') == 'url':
                        item['url'] = detail.get('value')
                        break
            
            # Extract device information
            if 'header' in activity and 'deviceInfo' in activity['header']:
                device_info = activity['header']['deviceInfo']
                item['device'] = {
                    'type': device_info.get('deviceType', 'Unknown'),
                    'name': device_info.get('deviceName', 'Unknown')
                }
            
            # Parse timestamp
            if item['timestamp']:
                try:
                    dt = datetime.fromisoformat(item['timestamp'].replace('Z', '+00:00'))
                    item['date'] = dt.strftime('%Y-%m-%d')
                    item['time'] = dt.strftime('%H:%M:%S')
                    item['datetime'] = dt
                except:
                    pass
            
            return item
            
        except Exception as e:
            print(f"Error parsing activity item: {e}")
            return None
    
    def export_to_json(self, history_items: List[Dict], filename: str = 'google_history.json'):
        """
        Export history items to JSON file.
        
        Args:
            history_items: List of history items
            filename: Output filename
        """
        # Remove datetime objects for JSON serialization
        export_items = []
        for item in history_items:
            export_item = item.copy()
            if 'datetime' in export_item:
                del export_item['datetime']
            export_items.append(export_item)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_items, f, indent=2, ensure_ascii=False)
        
        print(f"History exported to {filename}")
    
    def export_to_csv(self, history_items: List[Dict], filename: str = 'google_history.csv'):
        """
        Export history items to CSV file.
        
        Args:
            history_items: List of history items
            filename: Output filename
        """
        import csv
        
        if not history_items:
            print("No history items to export")
            return
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['timestamp', 'date', 'time', 'title', 'url', 'product', 'device']
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            
            writer.writeheader()
            for item in history_items:
                row = {k: v for k, v in item.items() if k in fieldnames}
                if 'device' in row and isinstance(row['device'], dict):
                    row['device'] = f"{row['device'].get('type', '')} - {row['device'].get('name', '')}"
                writer.writerow(row)
        
        print(f"History exported to {filename}")
    
    def print_summary(self, history_items: List[Dict]):
        """
        Print a summary of the retrieved history.
        
        Args:
            history_items: List of history items
        """
        if not history_items:
            print("No history items found")
            return
        
        print(f"\n{'='*80}")
        print(f"GOOGLE HISTORY SUMMARY")
        print(f"{'='*80}")
        print(f"Total items: {len(history_items)}")
        
        # Count by product
        products = {}
        for item in history_items:
            product = item.get('product', 'Unknown')
            products[product] = products.get(product, 0) + 1
        
        print(f"\nBy Product:")
        for product, count in sorted(products.items(), key=lambda x: x[1], reverse=True):
            print(f"  {product}: {count}")
        
        # Show recent items
        print(f"\nMost Recent Items:")
        for i, item in enumerate(history_items[:10], 1):
            print(f"\n{i}. {item.get('title', 'Unknown')}")
            print(f"   URL: {item.get('url', 'N/A')}")
            print(f"   Time: {item.get('timestamp', 'N/A')}")
            print(f"   Product: {item.get('product', 'N/A')}")
            if item.get('device'):
                print(f"   Device: {item['device']}")


def main():
    """Main function to run the history retriever."""
    print("="*80)
    print("Google Web History Retriever")
    print("="*80)
    print()
    
    # Initialize retriever
    retriever = GoogleHistoryRetriever()
    
    # Authenticate
    print("Step 1: Authentication")
    print("-" * 40)
    if not retriever.authenticate():
        print("\nAuthentication failed. Please set up credentials and try again.")
        return
    
    print("\nAuthentication successful!")
    
    # Retrieve history
    print("\nStep 2: Retrieving History")
    print("-" * 40)
    
    # Get user input for number of results
    try:
        max_results = input("\nHow many history items to retrieve? (default: 1000): ").strip()
        max_results = int(max_results) if max_results else 1000
    except ValueError:
        max_results = 1000
    
    history_items = retriever.get_history_via_myactivity(max_results=max_results)
    
    if not history_items:
        print("\nNo history items found or error occurred.")
        print("\nNote: Google's My Activity API may have limited data.")
        print("For complete Chrome history, you may need to access the local Chrome database.")
        return
    
    # Display summary
    retriever.print_summary(history_items)
    
    # Export options
    print("\n" + "="*80)
    print("Step 3: Export Options")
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
