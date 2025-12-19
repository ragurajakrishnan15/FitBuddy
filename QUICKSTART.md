# Quick Start Guide

## 🚀 Get Your Fitness App Running in 5 Minutes

### Step 1: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Configure Environment
```powershell
# Copy the template
copy .env.example .env

# Edit .env and add:
# - Your MySQL password (DB_PASSWORD)
# - Your Gemini API key (GEMINI_API_KEY)
# - A random secret key (SECRET_KEY)
```

**Get Gemini API Key (Free):**
Visit: https://makersuite.google.com/app/apikey

### Step 3: Setup Database
```powershell
# Make sure MySQL is running, then:
python database_setup.py
```

### Step 4: Run the App
```powershell
python app.py
```

### Step 5: Open Browser
Go to: http://localhost:5000

### Step 6: Login
Use test account:
- **Username:** testuser
- **Password:** password

---

## ⚡ Or Use Automated Setup

Run the setup script:
```powershell
.\setup.ps1
```

This will:
- ✅ Check Python installation
- ✅ Check MySQL service
- ✅ Create .env file
- ✅ Install dependencies
- ✅ Setup database

---

## 🎯 Features to Try

After logging in, try these AI-powered features:

1. **🏥 Injury Risk Prediction** - Analyze injury risks
2. **🧠 Mind Muscle Connection** - Improve workout form
3. **💪 Recovery Score** - Track your recovery
4. **🍎 Emotional Eating** - Get eating support
5. **🎯 NeuroResponse Trainer** - Neural training
6. **💬 Injury Chat** - AI prevention advice

---

## ⚠️ Troubleshooting

**Can't connect to database?**
- Check MySQL is running
- Verify credentials in .env

**Streamlit apps won't start?**
- Add GEMINI_API_KEY to .env
- Check ports 8501-8505 are free

**Import errors?**
- Run: `pip install -r requirements.txt`

---

## 📝 Need Help?

Check these files:
- **README.md** - Full documentation
- **BUG_FIXES_SUMMARY.md** - What was fixed
- **app.log** - Runtime logs

---

Happy fitness tracking! 💪
