# Complete Setup Guide for Google History Retriever

This guide will walk you through setting up both methods of retrieving your browsing history.

## Table of Contents
1. [Method 1: Google My Activity (OAuth2)](#method-1-google-my-activity-oauth2)
2. [Method 2: Local Chrome Database](#method-2-local-chrome-database)
3. [Comparison](#comparison)
4. [Troubleshooting](#troubleshooting)

---

## Method 1: Google My Activity (OAuth2)

**Best for**: Accessing Google service activity across all devices

### Prerequisites
- Python 3.7 or higher
- Google account
- Internet connection

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Create Google Cloud Project

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/
   - Sign in with your Google account

2. **Create a New Project**
   - Click the project dropdown at the top
   - Click "New Project"
   - Enter a project name (e.g., "History Retriever")
   - Click "Create"

3. **Enable Required APIs**
   - In the left sidebar, go to "APIs & Services" → "Library"
   - Search for and enable:
     - "My Activity API" (if available)
     - "Web History API" (if available)
   - Note: These APIs may have limited availability. The script will work with standard OAuth scopes.

### Step 3: Create OAuth2 Credentials

1. **Configure OAuth Consent Screen**
   - Go to "APIs & Services" → "OAuth consent screen"
   - Choose "External" user type (unless you have Google Workspace)
   - Click "Create"
   - Fill in required fields:
     - App name: "History Retriever"
     - User support email: Your email
     - Developer contact: Your email
   - Click "Save and Continue"
   - On the Scopes page, click "Save and Continue" (we'll add scopes in code)
   - On Test Users page, click "Add Users" and add your email
   - Click "Save and Continue"

2. **Create OAuth Client ID**
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Choose "Desktop app" as application type
   - Name it "History Retriever Desktop"
   - Click "Create"

3. **Download Credentials**
   - You'll see a dialog with your client ID and secret
   - Click "Download JSON"
   - Save the file as `credentials.json` in the same directory as the script
   - **Important**: Keep this file secure and don't share it!

### Step 4: Run the Script

```bash
python google_history_retriever.py
```

**First Run:**
1. The script will open a browser window
2. Sign in to your Google account
3. You'll see a warning "Google hasn't verified this app"
   - Click "Advanced"
   - Click "Go to History Retriever (unsafe)"
4. Review and grant the requested permissions
5. You'll see "The authentication flow has completed"
6. Close the browser window
7. The script will save your credentials to `token.pickle`

**Subsequent Runs:**
- The script will use saved credentials automatically
- No browser window will open unless credentials expire

### Step 5: Retrieve History

Follow the prompts:
- Enter how many items to retrieve
- View the summary
- Choose export format (JSON/CSV)

---

## Method 2: Local Chrome Database

**Best for**: Complete local Chrome history without OAuth setup

### Prerequisites
- Python 3.7 or higher
- Google Chrome installed
- Chrome must be **closed** when running the script

### Step 1: No Setup Required!

This method doesn't require any API setup or credentials.

### Step 2: Close Chrome

**Important**: Chrome locks its database while running. You must close Chrome completely:
- Close all Chrome windows
- Check system tray for Chrome icon and quit
- On Mac: Cmd+Q to quit Chrome
- On Windows: Right-click taskbar icon and close
- On Linux: `killall chrome` if needed

### Step 3: Run the Script

```bash
python chrome_history_local.py
```

### Step 4: Retrieve History

Follow the prompts:
- Confirm Chrome is closed
- Enter how many items to retrieve
- Optionally filter by search term
- View summary and top sites
- Choose export format

### Custom Chrome Profile Path

If you use a different Chrome profile or Chromium-based browser:

```python
from chrome_history_local import ChromeHistoryRetriever

# Custom path example
retriever = ChromeHistoryRetriever(custom_path='/path/to/your/History')
history = retriever.get_history(limit=1000)
```

**Common paths for other browsers:**
- **Chromium**: `~/.config/chromium/Default/History`
- **Brave**: `~/.config/BraveSoftware/Brave-Browser/Default/History`
- **Edge**: `~/.config/microsoft-edge/Default/History`
- **Opera**: `~/.config/opera/History`

---

## Comparison

| Feature | Google My Activity | Local Chrome Database |
|---------|-------------------|----------------------|
| **Setup Complexity** | High (OAuth2 setup) | None |
| **Chrome Must Be Closed** | No | Yes |
| **Data Source** | Google servers | Local computer |
| **History Scope** | Google services only | All websites |
| **Device Coverage** | All devices | Current device only |
| **Authentication** | OAuth2 (one-time) | None |
| **Internet Required** | Yes | No |
| **Privacy** | Data on Google servers | Data stays local |

### When to Use Each Method

**Use Google My Activity if:**
- You want history from all your devices
- You primarily use Google services
- You don't mind OAuth setup
- Chrome is currently running

**Use Local Chrome Database if:**
- You want complete local history
- You want all websites (not just Google)
- You prefer no cloud authentication
- You can close Chrome temporarily

---

## Troubleshooting

### Google My Activity Method

**Problem**: "Credentials file not found"
- **Solution**: Make sure `credentials.json` is in the same directory as the script

**Problem**: "API access denied" (403 error)
- **Solution**: 
  - Check OAuth consent screen is configured
  - Verify you're added as a test user
  - Try re-creating OAuth credentials

**Problem**: "No history items found"
- **Solution**:
  - Check your Google Activity settings at https://myactivity.google.com
  - Ensure "Web & App Activity" is enabled
  - Note: This API has limited data compared to full Chrome history

**Problem**: Browser doesn't open for authentication
- **Solution**:
  - Check firewall settings
  - Try running from a terminal with GUI access
  - Ensure port 8080 is not blocked

### Local Chrome Database Method

**Problem**: "Chrome history database not found"
- **Solution**:
  - Verify Chrome is installed
  - Check the path matches your OS
  - Use custom_path for non-standard installations

**Problem**: "Permission denied"
- **Solution**:
  - Close Chrome completely
  - Check Chrome isn't running in background
  - On Linux: `killall chrome`
  - On Mac: Cmd+Q to quit Chrome
  - On Windows: Check Task Manager for chrome.exe

**Problem**: "Database is locked"
- **Solution**:
  - Chrome is still running - close it completely
  - Wait a few seconds after closing Chrome
  - Check for Chrome processes in Task Manager

**Problem**: Wrong browser (using Brave, Edge, etc.)
- **Solution**: Use custom path parameter:
  ```python
  retriever = ChromeHistoryRetriever(custom_path='/path/to/browser/History')
  ```

---

## Security Best Practices

### For OAuth Method:
1. **Never commit credentials to version control**
   ```bash
   echo "credentials.json" >> .gitignore
   echo "token.pickle" >> .gitignore
   ```

2. **Keep credentials secure**
   - Don't share `credentials.json` or `token.pickle`
   - These files grant access to your Google account data

3. **Revoke access when done**
   - Visit: https://myaccount.google.com/permissions
   - Find your app and click "Remove Access"

### For Local Method:
1. **Protect exported files**
   - History files contain sensitive browsing data
   - Don't share or commit to version control
   ```bash
   echo "*.json" >> .gitignore
   echo "*.csv" >> .gitignore
   ```

2. **Secure your computer**
   - Anyone with file access can read Chrome history
   - Use disk encryption if possible

---

## Advanced Usage

### Filtering by Date Range (Local Method)

```python
from datetime import datetime, timedelta
from chrome_history_local import ChromeHistoryRetriever

retriever = ChromeHistoryRetriever()

# Last 7 days
end_date = datetime.now()
start_date = end_date - timedelta(days=7)

history = retriever.get_history(
    start_date=start_date,
    end_date=end_date,
    limit=500
)
```

### Search for Specific Sites

```python
# Find all visits to github.com
history = retriever.get_history(search_term='github.com', limit=100)
```

### Get Top Visited Sites

```python
top_sites = retriever.get_top_sites(limit=20)
for site in top_sites:
    print(f"{site['title']}: {site['visit_count']} visits")
```

---

## Next Steps

1. **Choose your method** based on the comparison above
2. **Follow the setup steps** for your chosen method
3. **Run the script** and retrieve your history
4. **Export to JSON/CSV** for further analysis
5. **Secure your data** following best practices

## Support

For issues or questions:
- Check the troubleshooting section above
- Review error messages carefully
- Ensure all prerequisites are met
- For Google API issues: https://developers.google.com/
- For Chrome database issues: Check Chrome is fully closed

---

## License

These scripts are provided as-is for personal use. Use responsibly and respect privacy.
