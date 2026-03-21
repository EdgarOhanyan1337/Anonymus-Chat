# Anonymous Chat Telegram Bot

A production-ready, scalable anonymous chat bot built with Python, aiogram 3.x, and PostgreSQL.

## Features
- **i18n Localization**: English and Russian support out of the box.
- **Matchmaking Queue**: Atomic queuing to prevent race conditions.
- **Anonymous Relay**: Support for Text, Photos, and Stickers.
- **Admin Panel**: Web-like Telegram admin panel for reports and ban/mute actions.
- **Punishment System**: Centralized checking of active bans and mutes.

## Requirements
- Python 3.10+
- PostgreSQL

## Setup Instructions

1. **Clone the repository / Navigate to directory:**
   ```bash
   cd Anon-chat
   ```

2. **Create a Python virtual environment and activate it:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/Mac:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables:**
   Copy `.env.example` to `.env` and fill in your details:
   ```bash
   cp .env.example .env
   ```
   *Make sure `BOT_TOKEN` is set, and update the `DB_*` config based on your PostgreSQL setup.*

5. **Initialize Database Schema:**
   Run Alembic migrations to create the tables in your PostgreSQL database:
   ```bash
   alembic upgrade head
   ```

6. **Create Assets directory:**
   You will need 3 placeholder images referenced in code:
   ```bash
   mkdir assets
   ```
   **Please manually place `welcome.jpg`, `chat_end.jpg`, and `admin.jpg` inside the `assets/` folder.** The bot will crash if it attempts to send them and they do not exist.

7. **Start the Bot:**
   ```bash
   python main.py
   ```

## Using the Admin Panel
To access the admin panel via the bot, type:
`/admin_panel <your_admin_password>`

The password is bound to `ADMIN_PASSWORD` in the `.env` file.
