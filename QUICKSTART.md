# Quick Start Guide 🚀

Get your Google browsing history in 3 easy steps!

## ⚡ Fastest Method (Recommended)

### Step 1: Install Dependencies

**Windows:**
```cmd
setup.bat
```

**Mac/Linux:**
```bash
chmod +x setup.sh
./setup.sh
```

Or manually:
```bash
pip install -r requirements.txt
```

### Step 2: Run Chrome History Reader

**⚠️ Important: Close Chrome first!**

```bash
python chrome_history_reader.py
```

### Step 3: Analyze Your History

```bash
python analyze_history.py report
```

**Done!** 🎉 Your history is exported to:
- `chrome_history.json` - Full data
- `chrome_history.csv` - Spreadsheet format

---

## 📊 What You Get

The script retrieves:
- ✅ **URLs** visited
- ✅ **Page titles**
- ✅ **Timestamps** (date & time)
- ✅ **Visit counts**
- ✅ **Time spent** on each page
- ✅ **Navigation type** (link, typed, bookmark, etc.)
- ✅ **Device info** (from local database)

---

## 🔍 Example Analysis

After running the scripts, you'll see:

```
📊 Browsing History Statistics
================================================================

📈 Overview:
  Total visits: 15,420
  Unique URLs: 8,732
  Manually typed URLs: 234

🌐 Top 10 Most Visited Domains:
  1,245  github.com
    892  stackoverflow.com
    678  google.com
    543  youtube.com
```

---

## 💡 Quick Commands

```bash
# Export Chrome history
python chrome_history_reader.py

# Generate analysis report
python analyze_history.py report

# Interactive analysis mode
python analyze_history.py interactive

# Search your history
python analyze_history.py search "python tutorial"
```

---

## 🤔 Troubleshooting

### "No Chrome-based browser history found"
→ Make sure Chrome is installed

### "Error copying database"
→ Close Chrome completely and try again

### "Module not found"
→ Run `pip install -r requirements.txt`

---

## 📚 Need More Help?

See the full documentation: [GOOGLE_HISTORY_README.md](GOOGLE_HISTORY_README.md)

---

## 🎯 Alternative: OAuth Method

If you need cross-device synced history:

1. Set up Google Cloud Project (see full README)
2. Download `client_secret.json`
3. Run: `python google_history_oauth.py`

**Note:** OAuth method is more complex and has API limitations.

---

**Ready? Let's go!** 🚀

```bash
python chrome_history_reader.py
```
