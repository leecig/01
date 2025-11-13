# Quick Start Guide

Get your Google browsing history in 5 minutes!

## Choose Your Method

### 🌐 Method 1: Google My Activity (Cloud-based)
**Pros**: Works across all devices, Chrome can stay open  
**Cons**: Requires OAuth setup, only Google services  

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Get credentials.json from Google Cloud Console
# See SETUP_GUIDE.md for detailed instructions

# 3. Run the script
python google_history_retriever.py
```

### 💻 Method 2: Local Chrome Database (Local-only)
**Pros**: No setup, complete history, all websites  
**Cons**: Chrome must be closed, current device only  

```bash
# 1. Close Chrome completely
# 2. Run the script
python chrome_history_local.py
```

## Quick Commands

### Get last 500 items from Chrome
```bash
python chrome_history_local.py
# When prompted: enter 500
```

### Search for specific website
```python
from chrome_history_local import ChromeHistoryRetriever

retriever = ChromeHistoryRetriever()
history = retriever.get_history(search_term='github.com', limit=100)
```

### Get history from last week
```python
from datetime import datetime, timedelta
from chrome_history_local import ChromeHistoryRetriever

retriever = ChromeHistoryRetriever()
end = datetime.now()
start = end - timedelta(days=7)
history = retriever.get_history(start_date=start, end_date=end)
```

### Export to JSON/CSV
Both scripts offer export options at the end, or use:
```python
retriever.export_to_json(history, 'my_history.json')
retriever.export_to_csv(history, 'my_history.csv')
```

## What Data You Get

### Google My Activity
- ✓ Timestamp (date & time)
- ✓ Page title
- ✓ URL (when available)
- ✓ Google product/service used
- ✓ Device information
- ✗ Visit duration
- ✗ Non-Google websites

### Local Chrome Database
- ✓ Timestamp (date & time)
- ✓ Page title
- ✓ URL
- ✓ Visit count
- ✓ Visit duration
- ✓ Navigation type (link, typed, bookmark, etc.)
- ✓ All websites (not just Google)
- ✗ Device information (local only)

## Troubleshooting

**"Credentials file not found"**  
→ Download credentials.json from Google Cloud Console

**"Permission denied"**  
→ Close Chrome completely

**"No history items found"**  
→ Check Google Activity settings or Chrome history isn't empty

**"Database is locked"**  
→ Chrome is still running - close it and wait a few seconds

## Security Notes

🔒 **Never commit these files:**
- `credentials.json` - Your OAuth credentials
- `token.pickle` - Your access tokens
- `*_history.json` - Your browsing history
- `*_history.csv` - Your browsing history

These are already in `.gitignore`.

## Need More Help?

- **Detailed setup**: See `SETUP_GUIDE.md`
- **Full documentation**: See `README_GOOGLE_HISTORY.md`
- **Code examples**: See `example_usage.py`

## Example Output

```
CHROME HISTORY SUMMARY
================================================================================
Total items: 1000
Date range: 2024-01-01 to 2024-01-15

By Navigation Type:
  link: 650
  typed: 200
  reload: 100
  bookmark: 50

Most Recent Items:

1. GitHub - Example Repository
   URL: https://github.com/user/repo
   Time: 2024-01-15T14:30:00
   Type: link
   Duration: 45.2 seconds
```

## Next Steps

1. Choose your method (cloud or local)
2. Follow the quick commands above
3. Export your history
4. Analyze your browsing patterns!

---

**Ready to start?** Run the appropriate script and follow the prompts!
