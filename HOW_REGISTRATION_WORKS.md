# 🚨 IMPORTANT: How Registration Works

## The Problem You're Having

You're trying to register in **Streamlit**, but registration happens in the **Flask app**!

---

## How Your App Works

Your fitness app has **TWO SEPARATE PARTS**:

### 1. Flask App (Main Website) - Port 5000
- **URL:** http://localhost:5000
- **What it does:**
  - ✅ User Registration
  - ✅ User Login
  - ✅ Dashboard
  - ✅ Launches Streamlit apps

### 2. Streamlit Apps (AI Features) - Ports 8501-8505
- **When they open:** AFTER you log in via Flask
- **What they do:**
  - Injury Risk Prediction
  - Mind Muscle Connection
  - Recovery Score
  - Emotional Eating
  - NeuroResponse Trainer

---

## ✅ Correct Registration Process

### Step 1: Start the Flask App
```powershell
py app.py
```

### Step 2: Open Flask App in Browser
Go to: **http://localhost:5000**

### Step 3: Click "Register"
On the homepage, click the **Register** button

### Step 4: Fill Registration Form
- Enter your full name
- Choose a username (3-50 characters)
- Create a password (6+ characters)
- Confirm your password
- Check "I agree to Terms"
- Click "Create Account"

### Step 5: Login
After successful registration, you'll be redirected to the login page.
- Enter your username
- Enter your password
- Click "Sign in"

### Step 6: Use AI Features
Now you're logged in! Click on any app card to launch the AI features.
These will open in new tabs (Streamlit apps).

---

## ❌ What NOT to Do

**DON'T try to register directly in Streamlit apps!**
- Streamlit apps don't have registration
- They're AI tools that work AFTER login
- Registration ONLY works in the Flask app at port 5000

---

## 🧪 Testing Right Now

I just tested your database and registration is working perfectly:

✅ Database: Connected
✅ Users table: Has fullname column
✅ Password hashing: Working (PBKDF2-SHA256)
✅ Test users created: 2 users in database

---

## 🎯 Quick Test

1. **Open Terminal:**
   ```powershell
   py app.py
   ```

2. **Open Browser:**
   ```
   http://localhost:5000
   ```

3. **Register a new account:**
   - Username: `myuser`
   - Password: `mypass123`
   - Fullname: `My Name`

4. **Login with your new account**

5. **Click any AI feature card** - it will open in a new tab

---

## 🔍 Already Have Test Accounts

These accounts already exist in your database:

| Username | Password | Fullname |
|----------|----------|----------|
| testuser | password | Test User |
| testregister | test123 | Test Registration |

You can use either of these to login immediately!

---

## 🐛 Still Having Issues?

If registration doesn't save:

1. **Check MySQL is running:**
   ```powershell
   Get-Service -Name "MySQL*"
   ```

2. **Check .env file has correct password:**
   Edit `.env` and make sure `DB_PASSWORD` matches your MySQL password

3. **Check the logs:**
   Look at `app.log` file for errors

4. **Verify database:**
   ```powershell
   py check_db.py
   ```

---

## 💡 Summary

- **Register at:** http://localhost:5000/register (Flask app)
- **NOT at:** http://localhost:8501 or any Streamlit port
- **Streamlit is for AI features AFTER login**
- **Your registration IS working - just use the right app!**

---

**Start the Flask app now:**
```powershell
py app.py
```

Then open: **http://localhost:5000**
