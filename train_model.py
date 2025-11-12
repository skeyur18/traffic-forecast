import joblib
import numpy as np
from sklearn.linear_model import LinearRegression

# Dummy dataset for training
# Features: [rain (0 or 1), traffic_density (0–100), distance_km]
X = np.array([
    [0, 10, 2],
    [1, 60, 2],
    [0, 30, 5],
    [1, 80, 5],
    [0, 40, 8],
    [1, 90, 8],
    [0, 20, 3],
    [1, 70, 3],
])

# Target variable: travel time (in minutes)
y = np.array([5, 15, 10, 25, 18, 30, 8, 20])

# Train model
model = LinearRegression()
model.fit(X, y)

# Save the trained model
joblib.dump(model, 'traffic_model.pkl')

print("✅ Model trained and saved as traffic_model.pkl")
