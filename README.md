# Smart Agriculture Assistant

A Python-based smart agriculture dashboard for crop and plant search, registration, disease detection, and plant details. This project uses Python for the frontend logic and MySQL for data storage, with a fallback in-memory dataset for local development when MySQL is not running.

## Features

- User registration and login
- Dashboard search with vegetables and fruits categories
- Real plant photos on dashboard cards and plant detail pages (internet connection required)
- Plant information such as disease, growth duration, climate, and fertiliser guidance
- Local AI photo analysis with three alternative disease results and Marathi care guidance
- MySQL schema for production use

## Project structure

- `app.py` – Flask application
- `sql/schema.sql` – MySQL database schema
- `templates/` – HTML pages
- `static/css/styles.css` – styling
- `static/models/` – local LiteRT model and its PlantVillage class labels
- `tests/test_app.py` – smoke tests

## Setup

1. Create a Python virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Configure MySQL and import schema:

   ```sql
   CREATE DATABASE smart_agriculture;
   USE smart_agriculture;
   SOURCE sql/schema.sql;
   ```

3. Set the MySQL connection environment variables in the same terminal before starting Flask:

   ```powershell
   $env:MYSQL_HOST="localhost"
   $env:MYSQL_USER="root"
   $env:MYSQL_PASSWORD="your_mysql_password"
   $env:MYSQL_DB="smart_agriculture"
   ```

4. Run the app:

   ```powershell
   python app.py
   ```

5. Open the browser at `http://127.0.0.1:5000`

## Notes

- Plant information uses a built-in fallback dataset. User registration and login require MySQL.
- Disease detection uses the MIT-licensed [Plant Diseases Lite model](https://huggingface.co/khhamid/plants-diseases-lite-model) with LiteRT. Uploaded images are processed locally in memory and are not saved or sent to an external AI service.
- The model recognizes 38 PlantVillage classes across 14 crops: apple, blueberry, cherry, corn, grape, orange, peach, bell pepper, potato, raspberry, soybean, squash, strawberry, and tomato. Its top three results are alternative guesses, not proof that several diseases are present at once. The model may not recognize crops or field conditions outside its training data.
- The displayed score is the model's output, not a calibrated probability. Confirm the result with an agriculture expert before choosing treatment.
- New registrations are saved in MySQL with hashed passwords. In MySQL Command Line Client, run `USE smart_agriculture; SELECT COUNT(*) AS registered_users FROM users;` to see the registration count, or `SELECT id, name, email, created_at FROM users ORDER BY created_at DESC;` to list registered users.
