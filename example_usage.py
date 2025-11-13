#!/usr/bin/env python3
"""
Example usage of both history retrieval methods.
This demonstrates how to use the scripts programmatically.
"""

from datetime import datetime, timedelta


def example_google_oauth():
    """Example: Using Google My Activity with OAuth2."""
    print("="*80)
    print("Example 1: Google My Activity (OAuth2)")
    print("="*80)
    
    from google_history_retriever import GoogleHistoryRetriever
    
    # Initialize retriever
    retriever = GoogleHistoryRetriever()
    
    # Authenticate (opens browser first time, uses saved credentials after)
    if retriever.authenticate():
        print("✓ Authentication successful")
        
        # Retrieve history
        history = retriever.get_history_via_myactivity(max_results=100)
        
        if history:
            print(f"✓ Retrieved {len(history)} items")
            
            # Show first few items
            print("\nFirst 3 items:")
            for i, item in enumerate(history[:3], 1):
                print(f"\n{i}. {item.get('title')}")
                print(f"   URL: {item.get('url')}")
                print(f"   Time: {item.get('timestamp')}")
            
            # Export to JSON
            retriever.export_to_json(history, 'my_google_history.json')
            print("\n✓ Exported to my_google_history.json")
        else:
            print("✗ No history items found")
    else:
        print("✗ Authentication failed")


def example_local_chrome():
    """Example: Using local Chrome database."""
    print("\n" + "="*80)
    print("Example 2: Local Chrome Database")
    print("="*80)
    print("⚠️  Make sure Chrome is closed!")
    
    from chrome_history_local import ChromeHistoryRetriever
    
    # Initialize retriever
    retriever = ChromeHistoryRetriever()
    
    # Get history from last 7 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    
    print(f"\nRetrieving history from {start_date.date()} to {end_date.date()}...")
    
    history = retriever.get_history(
        limit=100,
        start_date=start_date,
        end_date=end_date
    )
    
    if history:
        print(f"✓ Retrieved {len(history)} items")
        
        # Show first few items
        print("\nFirst 3 items:")
        for i, item in enumerate(history[:3], 1):
            print(f"\n{i}. {item.get('title')}")
            print(f"   URL: {item.get('url')}")
            print(f"   Time: {item.get('timestamp')}")
            print(f"   Type: {item.get('transition_type')}")
        
        # Get top sites
        print("\n" + "-"*80)
        print("Top 5 visited sites:")
        top_sites = retriever.get_top_sites(limit=5)
        for i, site in enumerate(top_sites, 1):
            print(f"{i}. {site['title']} - {site['visit_count']} visits")
        
        # Export to CSV
        retriever.export_to_csv(history, 'my_chrome_history.csv')
        print("\n✓ Exported to my_chrome_history.csv")
    else:
        print("✗ No history items found")


def example_search_specific_site():
    """Example: Search for specific website in Chrome history."""
    print("\n" + "="*80)
    print("Example 3: Search for Specific Site")
    print("="*80)
    
    from chrome_history_local import ChromeHistoryRetriever
    
    retriever = ChromeHistoryRetriever()
    
    # Search for GitHub visits
    search_term = "github.com"
    print(f"\nSearching for visits to '{search_term}'...")
    
    history = retriever.get_history(search_term=search_term, limit=50)
    
    if history:
        print(f"✓ Found {len(history)} visits to {search_term}")
        
        # Show recent visits
        print(f"\nRecent visits to {search_term}:")
        for i, item in enumerate(history[:5], 1):
            print(f"\n{i}. {item.get('title')}")
            print(f"   URL: {item.get('url')}")
            print(f"   Time: {item.get('timestamp')}")
    else:
        print(f"✗ No visits to {search_term} found")


def main():
    """Run examples."""
    print("\n" + "="*80)
    print("Google History Retriever - Example Usage")
    print("="*80)
    print("\nThis script demonstrates how to use both history retrieval methods.")
    print("\nChoose an example to run:")
    print("1. Google My Activity (OAuth2) - requires credentials.json")
    print("2. Local Chrome Database - requires Chrome to be closed")
    print("3. Search for specific site in Chrome history")
    print("4. Run all examples")
    print("0. Exit")
    
    choice = input("\nEnter choice (0-4): ").strip()
    
    if choice == '1':
        example_google_oauth()
    elif choice == '2':
        example_local_chrome()
    elif choice == '3':
        example_search_specific_site()
    elif choice == '4':
        try:
            example_google_oauth()
        except Exception as e:
            print(f"Error in Google OAuth example: {e}")
        
        try:
            example_local_chrome()
        except Exception as e:
            print(f"Error in local Chrome example: {e}")
        
        try:
            example_search_specific_site()
        except Exception as e:
            print(f"Error in search example: {e}")
    elif choice == '0':
        print("Exiting...")
        return
    else:
        print("Invalid choice")
    
    print("\n" + "="*80)
    print("Done!")
    print("="*80)


if __name__ == '__main__':
    main()
