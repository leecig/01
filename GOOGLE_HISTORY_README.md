# Google Browsing History Retrieval Scripts

This repository contains Python scripts to retrieve and export your Google browsing history using different approaches.

## 📋 Table of Contents

- [Overview](#overview)
- [Two Approaches](#two-approaches)
- [Quick Start](#quick-start)
- [Detailed Setup](#detailed-setup)
- [Usage](#usage)
- [Output Format](#output-format)
- [Troubleshooting](#troubleshooting)

---

## 🔍 Overview

Google doesn't provide a direct API to programmatically access your My Activity browsing history. This repository provides **two alternative approaches**:

1. **OAuth-based approach** (`google_history_oauth.py`) - Uses Google's Data Portability API
2. **Local database approach** (`chrome_history_reader.py`) - Reads Chrome's local SQLite database ⭐ **RECOMMENDED**

---

## 🎯 Two Approaches

### Approach 1: Google Data Portability API (OAuth)

**File:** `google_history_oauth.py`

**Pros:**
- Official Google API
- Includes synced history from all devices
- Access to broader My Activity data

**Cons:**
- ⚠️ Limited API - Google doesn't provide direct My Activity access
- Requires Google Cloud Project setup
- Complex OAuth setup
- May require manual export via Google Takeout

**Use when:** You need cross-device history and are willing to set up OAuth credentials.

---

### Approach 2: Chrome Local Database Reader ⭐ **RECOMMENDED**

**File:** `chrome_history_reader.py`

**Pros:**
- ✅ No OAuth required
- ✅ Works immediately
- ✅ Comprehensive local history data
- ✅ Includes visit counts, timestamps, navigation types
- ✅ Exports to JSON and CSV
- ✅ Built-in statistics

**Cons:**
- Only accesses local Chrome/Chromium history
- Requires browser to be closed during read
- Doesn't include synced history from other devices

**Use when:** You want quick, easy access to your local browsing history.

---

## 🚀 Quick Start

### Option A: Chrome History Reader (Easiest)

```bash
# Install dependencies
pip install -r requirements.txt

# Run the script
python chrome_history_reader.py
```

That's it! The script will:
1. Automatically find your Chrome history database
2. Read all browsing history
3. Generate statistics
4. Export to JSON and CSV

### Option B: Google OAuth Approach

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up Google Cloud Project (see detailed setup below)

# 3. Download OAuth credentials as client_secret.json

# 4. Run the script
python google_history_oauth.py
```

---

## 🔧 Detailed Setup

### Chrome History Reader Setup

**No setup required!** Just run:

```bash
python chrome_history_reader.py
```

Supported browsers:
- Google Chrome
- Microsoft Edge (Chromium)
- Brave Browser
- Chromium

---

### Google OAuth Setup (For Data Portability API)

#### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Note your project ID

#### Step 2: Enable Data Portability API

1. In your project, go to **APIs & Services** > **Library**
2. Search for "Data Portability API"
3. Click **Enable**

#### Step 3: Configure OAuth Consent Screen

1. Go to **APIs & Services** > **OAuth consent screen**
2. Choose **External** user type (or Internal if you have Google Workspace)
3. Fill in required fields:
   - App name
   - User support email
   - Developer contact email
4. Click **Save and Continue**

#### Step 4: Add Scopes

1. Click **Add or Remove Scopes**
2. Add these scopes:
   - `https://www.googleapis.com/auth/dataportability.myactivity.search`
   - `https://www.googleapis.com/auth/dataportability.myactivity.youtube`
   - `https://www.googleapis.com/auth/dataportability.myactivity.maps`
3. Click **Update** then **Save and Continue**

#### Step 5: Add Test Users

1. Add your Google email as a test user
2. Click **Save and Continue**

#### Step 6: Create OAuth Credentials

1. Go to **APIs & Services** > **Credentials**
2. Click **Create Credentials** > **OAuth client ID**
3. Choose **Desktop app** as application type
4. Name it (e.g., "Browsing History App")
5. Click **Create**

#### Step 7: Download Credentials

1. Click the download button (⬇️) next to your new OAuth client
2. Save the file as `client_secret.json` in the same directory as the script

#### Step 8: Run the Script

```bash
python google_history_oauth.py
```

The script will:
1. Open a browser window for you to log in
2. Save authentication token for future use
3. Attempt to retrieve your browsing history

---

## 📖 Usage

### Chrome History Reader

```bash
# Basic usage
python chrome_history_reader.py

# The script will automatically:
# - Find your Chrome history database
# - Create a temporary copy
# - Read all history entries
# - Generate statistics
# - Export to chrome_history.json and chrome_history.csv
```

**Important:** Close Chrome before running the script to avoid database locking issues.

### Google OAuth Script

```bash
# First run - will open browser for authentication
python google_history_oauth.py

# Subsequent runs - uses saved token
python google_history_oauth.py
```

**Note:** Due to API limitations, this script provides information about alternative methods like Google Takeout.

---

## 📊 Output Format

### Chrome History JSON Structure

```json
{
  "metadata": {
    "browser": "Chrome",
    "system": "Windows",
    "exported_at": "2025-11-13T10:30:00",
    "total_entries": 15420
  },
  "history": [
    {
      "id": 12345,
      "url": "https://example.com/page",
      "title": "Example Page Title",
      "visit_count": 3,
      "typed_count": 1,
      "visit_time": "2025-11-13T09:15:23",
      "date": "2025-11-13",
      "time": "09:15:23",
      "duration_seconds": 45.2,
      "transition_type": "link",
      "was_typed": true,
      "is_hidden": false
    }
  ]
}
```

### CSV Format

The CSV export includes all the same fields in a spreadsheet-friendly format:

```csv
id,url,title,visit_count,typed_count,visit_time,date,time,duration_seconds,transition_type,was_typed,is_hidden
12345,https://example.com,Example Page,3,1,2025-11-13T09:15:23,2025-11-13,09:15:23,45.2,link,True,False
```

### Available Data Fields

| Field | Description |
|-------|-------------|
| `url` | Full URL of visited page |
| `title` | Page title |
| `visit_time` | ISO 8601 timestamp of visit |
| `date` | Date of visit (YYYY-MM-DD) |
| `time` | Time of visit (HH:MM:SS) |
| `visit_count` | Number of times URL was visited |
| `typed_count` | Number of times URL was manually typed |
| `duration_seconds` | Time spent on page (seconds) |
| `transition_type` | How user navigated to page (link, typed, bookmark, etc.) |
| `was_typed` | Whether URL was manually typed |
| `is_hidden` | Whether visit is hidden from history UI |

### Transition Types

- `link` - User clicked a link
- `typed` - User typed URL in address bar
- `auto_bookmark` - User clicked a bookmark
- `form_submit` - User submitted a form
- `reload` - User reloaded the page
- `generated` - Generated page (e.g., start page)
- `keyword` - Keyword search

---

## 📈 Statistics Output

The Chrome history reader provides comprehensive statistics:

```
📊 Browsing History Statistics
================================================================

📈 Overview:
  Total visits: 15,420
  Unique URLs: 8,732
  Manually typed URLs: 234

📅 Date Range:
  From: 2024-01-15 08:30:12
  To:   2025-11-13 10:15:45

🌐 Top 10 Most Visited Domains:
    1,245  github.com
      892  stackoverflow.com
      678  google.com
      543  youtube.com
      ...

🔄 Navigation Types:
    8,234  link
    2,145  typed
    1,876  reload
      ...
```

---

## 🔧 Troubleshooting

### Chrome History Reader Issues

#### "No Chrome-based browser history found"

**Solution:**
- Ensure Chrome (or Chromium-based browser) is installed
- Check the searched paths in the error message
- Verify the browser profile location is standard

#### "Error copying database"

**Solution:**
- Close Chrome completely (check system tray)
- Kill Chrome processes in Task Manager (Windows) or Activity Monitor (Mac)
- Run the script again

#### "Database error"

**Solution:**
- Ensure you have read permissions for the history file
- Try running with administrator/sudo privileges
- Check if antivirus is blocking access

---

### Google OAuth Issues

#### "client_secret.json not found"

**Solution:**
- Follow the "Detailed Setup" section above
- Download OAuth credentials from Google Cloud Console
- Save as `client_secret.json` in script directory

#### "Data Portability API access denied" (403 error)

**Solution:**
1. Verify API is enabled in Google Cloud Console
2. Check OAuth consent screen is properly configured
3. Add your email as a test user
4. Ensure required scopes are added

#### "No browsing history retrieved"

**Note:** This is expected! Google's Data Portability API has limitations.

**Alternatives:**
1. Use `chrome_history_reader.py` for local history
2. Use [Google Takeout](https://takeout.google.com/) for manual export
3. Visit [myactivity.google.com](https://myactivity.google.com/) for web interface

---

## 🔐 Privacy & Security

### Local Security

- **Token storage:** OAuth tokens are saved in `token.pickle` - keep this file secure
- **History data:** Exported JSON/CSV files contain your complete browsing history
- **Recommendations:**
  - Don't share `token.pickle` or `client_secret.json`
  - Store exported files securely
  - Delete exports after use if they contain sensitive data

### Google OAuth Scopes

The scripts request minimal necessary scopes:
- `dataportability.myactivity.search` - Search and browsing activity
- `dataportability.myactivity.youtube` - YouTube watch history
- `dataportability.myactivity.maps` - Maps activity

---

## 📝 Requirements

Python 3.7+ required.

### Dependencies

```
google-auth==2.27.0
google-auth-oauthlib==1.2.0
google-auth-httplib2==0.2.0
google-api-python-client==2.116.0
```

Install with:
```bash
pip install -r requirements.txt
```

---

## 🎯 Which Script Should I Use?

### Use `chrome_history_reader.py` if you want:
- ✅ Quick and easy local history export
- ✅ No OAuth setup hassle
- ✅ Comprehensive local browsing data
- ✅ CSV export for spreadsheet analysis
- ✅ Built-in statistics

### Use `google_history_oauth.py` if you need:
- Cross-device synced history
- Integration with other Google services
- Official Google API approach

**Recommendation:** Start with `chrome_history_reader.py` - it's simpler and provides excellent local history data.

---

## 📚 Additional Resources

- [Chrome History Database Schema](https://www.forensicswiki.org/wiki/Google_Chrome)
- [Google Data Portability API](https://developers.google.com/data-portability)
- [Google Takeout](https://takeout.google.com/)
- [OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)

---

## ⚖️ Legal & Ethical Considerations

- These scripts are intended for **personal use only**
- Only access your own browsing history
- Respect privacy and data protection laws
- Don't use these tools to access others' data without explicit permission
- Be aware of your organization's IT policies if using on work devices

---

## 🐛 Known Limitations

### Chrome History Reader
- Only accesses local browser database
- Doesn't include synced history from other devices
- Requires browser to be closed during read
- May not capture all Chrome sync data

### Google OAuth Script
- Limited by Google API availability
- No direct My Activity API access
- May require manual Google Takeout export
- Complex initial setup

---

## 🤝 Contributing

Found a bug or have a suggestion? Contributions are welcome!

---

## 📄 License

MIT License - Use freely with attribution.

---

## 🙏 Acknowledgments

- Google for providing Data Portability API
- Chrome for maintaining accessible SQLite database format
- Python community for excellent libraries

---

**Happy browsing history exploring! 🚀**
