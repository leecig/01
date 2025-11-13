# 🌐 Google Browsing History Retriever

Complete Python solution for retrieving your Google browsing history with OAuth2 authentication and local database access.

## 🎯 Overview

This project provides **two powerful methods** to retrieve your browsing history:

1. **OAuth2 Cloud Method** (`google_history_retriever.py`)
   - Access Google My Activity across all devices
   - One-time browser authentication
   - Automatic credential management

2. **Local Database Method** (`chrome_history_local.py`)
   - Direct access to Chrome's SQLite database
   - Complete local browsing history
   - No API setup required

## ⚡ Quick Start

### Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Test installation
python test_installation.py
```

### Usage

**Method 1: Google OAuth (Cloud)**
```bash
python google_history_retriever.py
```

**Method 2: Local Chrome Database**
```bash
# Close Chrome first!
python chrome_history_local.py
```

## 📚 Documentation

| File | Description |
|------|-------------|
| **QUICK_START.md** | 5-minute quick start guide |
| **SETUP_GUIDE.md** | Detailed setup instructions for both methods |
| **README_GOOGLE_HISTORY.md** | Complete documentation and API details |
| **HISTORY_RETRIEVER_SUMMARY.md** | Project overview and features |
| **example_usage.py** | Working code examples |
| **test_installation.py** | Verify your installation |

## 🎨 Features

### Google OAuth Method
- ✅ Browser-based authentication (one-time)
- ✅ Automatic token refresh
- ✅ Cross-device history
- ✅ Google services activity
- ✅ Device information
- ✅ Export to JSON/CSV

### Local Database Method
- ✅ No API setup needed
- ✅ Complete browsing history
- ✅ All websites (not just Google)
- ✅ Visit duration tracking
- ✅ Navigation type analysis
- ✅ Date range filtering
- ✅ Keyword search
- ✅ Top sites statistics
- ✅ Export to JSON/CSV

## 📊 Data Retrieved

| Information | OAuth Method | Local Method |
|-------------|--------------|--------------|
| Timestamp | ✅ | ✅ |
| URL | ✅ | ✅ |
| Page Title | ✅ | ✅ |
| Visit Count | ❌ | ✅ |
| Visit Duration | ❌ | ✅ |
| Device Info | ✅ | ❌ |
| Navigation Type | ❌ | ✅ |
| All Websites | ❌ | ✅ |

## 🚀 Examples

### Basic Usage
```python
# OAuth Method
from google_history_retriever import GoogleHistoryRetriever

retriever = GoogleHistoryRetriever()
retriever.authenticate()
history = retriever.get_history_via_myactivity(max_results=1000)
retriever.export_to_json(history)
```

```python
# Local Method
from chrome_history_local import ChromeHistoryRetriever

retriever = ChromeHistoryRetriever()
history = retriever.get_history(limit=1000)
retriever.export_to_csv(history)
```

### Advanced Usage
```python
# Search for specific website
history = retriever.get_history(search_term='github.com', limit=100)

# Get history from last week
from datetime import datetime, timedelta
end = datetime.now()
start = end - timedelta(days=7)
history = retriever.get_history(start_date=start, end_date=end)

# Get top visited sites
top_sites = retriever.get_top_sites(limit=20)
```

## 🔒 Security

**Protected files** (already in `.gitignore`):
- `credentials.json` - OAuth2 credentials
- `token.pickle` - Access tokens
- `*_history.json` - Exported history
- `*_history.csv` - Exported history

**Best practices**:
- Never commit credentials to version control
- Keep exported history files secure
- Revoke OAuth access when done
- Use disk encryption for sensitive data

## 🛠️ Requirements

- Python 3.7+
- Dependencies in `requirements.txt`:
  - google-auth-oauthlib
  - google-auth-httplib2
  - google-api-python-client
  - requests

## 📦 Project Structure

```
.
├── google_history_retriever.py      # OAuth2 cloud method
├── chrome_history_local.py          # Local database method
├── example_usage.py                 # Code examples
├── test_installation.py             # Installation test
├── requirements.txt                 # Python dependencies
├── QUICK_START.md                   # Quick start guide
├── SETUP_GUIDE.md                   # Detailed setup
├── README_GOOGLE_HISTORY.md         # Full documentation
└── HISTORY_RETRIEVER_SUMMARY.md     # Project summary
```

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Credentials file not found" | Download from Google Cloud Console |
| "Permission denied" | Close Chrome completely |
| "Database is locked" | Chrome is still running |
| "No history items found" | Check Google Activity settings |
| "API access denied" | Configure OAuth consent screen |

See **SETUP_GUIDE.md** for detailed troubleshooting.

## 🎓 Use Cases

- Personal browsing analytics
- Time tracking and productivity analysis
- Research and data analysis
- Privacy audits
- Browsing history backup
- Website visit statistics

## 📖 Getting Started

1. **Read the documentation**
   - Start with `QUICK_START.md` for fastest setup
   - Or `SETUP_GUIDE.md` for detailed instructions

2. **Choose your method**
   - Need cross-device? → OAuth method
   - Need complete local history? → Local method

3. **Install and test**
   ```bash
   pip install -r requirements.txt
   python test_installation.py
   ```

4. **Run the script**
   ```bash
   python google_history_retriever.py
   # or
   python chrome_history_local.py
   ```

## 🌟 Advantages

### vs Chrome's Built-in Export
- Programmatic access
- Filter by date/search term
- Visit duration and counts
- Navigation pattern analysis
- Multiple export formats

### vs Google Takeout
- Instant access (no waiting)
- Selective retrieval
- Programmatic processing
- Regular updates possible
- No manual download

## 🤝 Contributing

This is a personal use script. Feel free to modify and extend for your needs.

## ⚖️ License

Provided as-is for personal use. Respects Google's API terms of service.

## 🔗 Resources

- [Google Cloud Console](https://console.cloud.google.com/)
- [Google My Activity](https://myactivity.google.com/)
- [OAuth2 Documentation](https://developers.google.com/identity/protocols/oauth2)

## 💡 Tips

- **First time?** Start with the local method (easier setup)
- **Need cross-device?** Use the OAuth method
- **Want both?** Use both scripts for complete coverage
- **Analyzing data?** Export to CSV for spreadsheet analysis
- **Programming?** Use JSON export for further processing

## 📞 Support

- Check `SETUP_GUIDE.md` for detailed instructions
- Review `HISTORY_RETRIEVER_SUMMARY.md` for features
- Run `test_installation.py` to verify setup
- See `example_usage.py` for code examples

---

**Status**: ✅ Ready to use  
**Python**: 3.7+  
**Created**: November 2024  

**Get started now**: `python test_installation.py`
