# Fitness App - AI-Powered Personal Fitness Companion

A comprehensive fitness application with AI-powered features including injury risk prediction, mind-muscle connection analysis, recovery tracking, emotional eating support, and neuro-response training.

## Features

- 🏥 **Injury Risk Prediction** - Analyze workout patterns and predict injury risks
- 🧠 **Mind Muscle Connection** - Enhance workout effectiveness
- 💪 **Recovery Readiness Score** - Track recovery and optimize training
- 🍎 **Emotional Eating Companion** - Support for healthy eating habits
- 🎯 **NeuroResponse Trainer** - Train neural responses for better outcomes
- 💬 **Injury Prevention Chat** - AI-powered injury prevention advice

## Prerequisites

- Python 3.8 or higher
- MySQL Server 8.0 or higher
- Google Gemini API key (free at https://makersuite.google.com/app/apikey)

## Installation

1. **Clone or download the project**

2. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   
   Copy `.env.example` to `.env` and fill in your values:
   ```powershell
   copy .env.example .env
   ```
   
   Edit `.env` and add your configuration:
   ```
   SECRET_KEY=your-secure-secret-key-here
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your-mysql-password
   DB_NAME=fitness_app
   GEMINI_API_KEY=your-gemini-api-key
   ```

4. **Set up the database**
   ```powershell
   python database_setup.py
   ```
   
   This will:
   - Create the `fitness_app` database
   - Create the `users` table
   - Add a test user (username: `testuser`, password: `password`)

5. **Run the application**
   ```powershell
   python app.py
   ```

6. **Access the app**
   
   Open your browser and go to: `http://localhost:5000`

## Test Account

- **Username:** testuser
- **Password:** password

## Project Structure

```
fitness app/
├── app.py                      # Main Flask application
├── database_setup.py           # Database initialization
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── README.md                  # This file
├── static/                    # CSS files
├── templates/                 # HTML templates
├── utils/
│   └── streamlit_runner.py   # Streamlit app manager
└── streamlit_apps/            # AI-powered features
    ├── injury_risk/
    ├── mind_muscle/
    ├── recovery_score/
    ├── emotional_eating/
    └── neuro_trainer/
```

## Configuration

### Database Configuration

The app uses MySQL. Update these in your `.env` file:
- `DB_HOST` - MySQL host (default: localhost)
- `DB_USER` - MySQL username (default: root)
- `DB_PASSWORD` - Your MySQL password
- `DB_NAME` - Database name (default: fitness_app)

### API Keys

Get a free Google Gemini API key at: https://makersuite.google.com/app/apikey

Add it to your `.env` file as `GEMINI_API_KEY`

### Security

- Change `SECRET_KEY` to a random string in production
- Never commit `.env` file to version control
- Use strong passwords for database and user accounts

## Troubleshooting

### Database Connection Errors

1. Make sure MySQL is running
2. Verify credentials in `.env` file
3. Check if `fitness_app` database exists
4. Run `python database_setup.py` to recreate tables

### Streamlit Apps Not Starting

1. Check if the ports (8501-8505) are available
2. Verify `GEMINI_API_KEY` is set in `.env`
3. Check `app.log` for error messages
4. Try restarting the Flask app

### API Key Errors

1. Verify your Gemini API key is valid
2. Check your API quota at Google AI Studio
3. Ensure `.env` file is in the root directory

## Logging

The app logs to both console and `app.log` file. Check this file for debugging issues.

## Development

To run in development mode with debug enabled:

1. Set in `.env`:
   ```
   FLASK_DEBUG=True
   FLASK_ENV=development
   ```

2. Restart the app

## Security Notes

- Passwords are hashed using PBKDF2-SHA256
- Session cookies are secure with 7-day lifetime
- Never expose `.env` file or credentials
- Use HTTPS in production
- Keep dependencies updated

## Support

For issues or questions:
1. Check the logs in `app.log`
2. Verify all environment variables are set
3. Ensure MySQL is running
4. Check API key validity

## License

This project is for educational purposes.
