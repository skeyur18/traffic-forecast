from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import joblib
import requests
import os

# --- APP SETUP ---
app = Flask(__name__)
app.secret_key = "secret123"

# --- MODEL LOADING ---
model_path = "traffic_model.pkl"

# Check model file size and load safely
if os.path.exists(model_path) and os.path.getsize(model_path) > 0:
    model = joblib.load(model_path)
else:
    model = None
    print("⚠️ Warning: 'traffic_model.pkl' is missing or empty. Please train and save the model again.")

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect('users.db')
    cur = conn.cursor()

    # Create tables if not exist
    cur.execute('''CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )''')

    cur.execute('''CREATE TABLE IF NOT EXISTS routes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        start TEXT,
        destination TEXT,
        total_time REAL
    )''')

    conn.commit()
    conn.close()

init_db()

# --- ROUTES ---

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('users.db')
        cur = conn.cursor()

        try:
            cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            conn.close()
            return "⚠️ Username already exists. Try another."

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('users.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cur.fetchone()
        conn.close()

        if user:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return "❌ Invalid username or password."

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('home'))


@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))

    # ✅ Pass Google Maps API key securely to frontend
    google_api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    return render_template('dashboard.html', user=session['username'], google_api_key=google_api_key)


# --- WEATHER API ---
@app.route('/weather', methods=['POST'])
def weather():
    city = request.json.get('city')

    # ✅ Securely load OpenWeather API key
    api_key = os.getenv("OPENWEATHER_API_KEY")

    if not api_key:
        return jsonify({'error': 'Missing OpenWeather API key in environment variables'}), 500

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

    try:
        res = requests.get(url).json()
        weather_desc = res['weather'][0]['description']
        raining = 1 if "rain" in weather_desc.lower() else 0
        return jsonify({'raining': raining, 'weather': weather_desc})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# --- PREDICTION API ---
@app.route('/predict', methods=['POST'])
def predict():
    if not model:
        return jsonify({'error': "Model not found or empty. Please retrain."}), 500

    data = request.json
    try:
        raining = int(data['raining'])
        distance = float(data['distance'])
        hour = int(data['hour'])
        traffic_level = int(data['traffic_level'])

        prediction = model.predict([[raining, distance, hour, traffic_level]])[0]
        return jsonify({'predicted_time': round(float(prediction), 2)})

    except Exception as e:
        return jsonify({'error': str(e)}), 400


# --- MAIN RUN ---
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
