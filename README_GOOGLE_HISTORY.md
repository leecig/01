# Google Web History Retriever

A Python script to retrieve your Google browsing history using OAuth2 authentication with browser-based login.

## Features

- **One-time OAuth2 Setup**: Opens browser window for initial login, then saves credentials for future use
- **Comprehensive Data Retrieval**: Extracts timestamp, date, time, URL, page title, product/service, and device information
- **Multiple Export Formats**: Export to JSON or CSV
- **Automatic Token Refresh**: Handles expired tokens automatically
- **Detailed Summary**: Shows statistics and recent browsing activity

## Important Notes

⚠️ **API Limitations**: Google does not provide a direct public API for Chrome browser history. This script uses the **Google My Activity API**, which tracks:
- Google Search queries
- YouTube videos watched
- Websites visited while signed into Google
- Google Maps searches
- Other Google service activity

For **complete local Chrome history**, you would need to access Chrome's local SQLite database directly (see Alternative Approach below).

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Google Cloud Project & OAuth2 Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the following APIs:
   - **My Activity API** (if available)
   - Search for "Activity" in the API Library
4. Create OAuth2 Credentials:
   - Go to **APIs & Services** → **Credentials**
   - Click **Create Credentials** → **OAuth client ID**
   - Choose **Desktop app** as the application type
   - Give it a name (e.g., "History Retriever")
   - Click **Create**
5. Download the credentials:
   - Click the download button (⬇️) next to your newly created OAuth client
   - Save the file as `credentials.json` in the same directory as the script

### 3. Configure OAuth Consent Screen (if needed)

If this is your first time setting up OAuth:
1. Go to **APIs & Services** → **OAuth consent screen**
2. Choose **External** (unless you have a Google Workspace account)
3. Fill in the required fields:
   - App name
   - User support email
   - Developer contact email
4. Add your email as a test user under **Test users**
5. Save and continue

## Usage

### Basic Usage

```bash
python google_history_retriever.py
```

The script will:
1. Check for saved credentials (after first run)
2. Open a browser window for authentication (first time only)
3. Ask how many history items to retrieve
4. Display a summary of your browsing history
5. Offer to export to JSON/CSV

### First Run

On the first run:
1. A browser window will open
2. Sign in to your Google account
3. Grant the requested permissions
4. The script will save your credentials to `token.pickle`
5. Future runs will use the saved credentials automatically

### Subsequent Runs

The script will automatically use saved credentials. If they expire, it will refresh them automatically.

## Output Formats

### JSON Export (`google_history.json`)

```json
[
  {
    "timestamp": "2024-01-15T14:30:00Z",
    "date": "2024-01-15",
    "time": "14:30:00",
    "title": "Example Search Query",
    "url": "https://www.google.com/search?q=example",
    "product": "Search",
    "device": {
      "type": "Desktop",
      "name": "Chrome on Windows"
    }
  }
]
```

### CSV Export (`google_history.csv`)

| timestamp | date | time | title | url | product | device |
|-----------|------|------|-------|-----|---------|--------|
| 2024-01-15T14:30:00Z | 2024-01-15 | 14:30:00 | Example | https://... | Search | Desktop - Chrome |

## Files Created

- `token.pickle` - Saved OAuth2 credentials (keep this secure!)
- `credentials.json` - OAuth2 client configuration (from Google Cloud Console)
- `google_history.json` - Exported history in JSON format
- `google_history.csv` - Exported history in CSV format

## Security Notes

🔒 **Keep these files secure:**
- `credentials.json` - Contains your OAuth2 client ID and secret
- `token.pickle` - Contains your access and refresh tokens

⚠️ **Do not commit these files to version control!** Add them to `.gitignore`:

```
credentials.json
token.pickle
google_history.json
google_history.csv
```

## Troubleshooting

### "Credentials file not found"
- Make sure you've downloaded `credentials.json` from Google Cloud Console
- Place it in the same directory as the script

### "API access denied" or 403 errors
- Ensure you've enabled the My Activity API in Google Cloud Console
- Check that your OAuth consent screen is properly configured
- Verify you're listed as a test user (for external apps)

### "No history items found"
- Google My Activity may have limited data depending on your privacy settings
- Check your activity settings at [myactivity.google.com](https://myactivity.google.com)
- Ensure "Web & App Activity" is enabled in your Google Account settings

### Browser doesn't open for authentication
- The script uses `run_local_server()` which starts a local web server
- Make sure port 8080 or similar is not blocked by a firewall
- Try running the script from a terminal with GUI access

## Alternative Approach: Local Chrome History

For complete Chrome browsing history (not just Google services), you can access Chrome's local SQLite database:

**Chrome History Database Locations:**
- **Linux**: `~/.config/google-chrome/Default/History`
- **macOS**: `~/Library/Application Support/Google/Chrome/Default/History`
- **Windows**: `%LOCALAPPDATA%\Google\Chrome\User Data\Default\History`

You can query this database directly using Python's `sqlite3` module. However, note that:
- Chrome must be closed to access the database
- This only works on the local machine
- No OAuth is needed (direct file access)

## Privacy & Data Usage

This script:
- Only accesses data you explicitly authorize
- Stores credentials locally on your machine
- Does not send data to any third-party services
- Respects Google's API terms of service

You can revoke access at any time:
1. Go to [Google Account Permissions](https://myaccount.google.com/permissions)
2. Find the app and click **Remove Access**

## License

This script is provided as-is for personal use.

## Support

For issues related to:
- **Google APIs**: Check [Google API Documentation](https://developers.google.com/apis-explorer)
- **OAuth2**: See [Google OAuth2 Guide](https://developers.google.com/identity/protocols/oauth2)
- **Script bugs**: Review the code and error messages
