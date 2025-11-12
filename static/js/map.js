

let map, directionsService, directionsRenderer;

function initMap() {
  map = new google.maps.Map(document.getElementById("map"), {
    zoom: 7,
    center: { lat: 12.9716, lng: 77.5946 },
  });
  directionsService = new google.maps.DirectionsService();
  directionsRenderer = new google.maps.DirectionsRenderer();
  directionsRenderer.setMap(map);
}

async function calculateRoute() {
  const start = document.getElementById('start').value;
  const destination = document.getElementById('destination').value;
  const city = document.getElementById('city').value;
  const hour = new Date().getHours();

  // 1️⃣ Get Weather Info
  const weatherRes = await fetch('/weather', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({city})
  });
  const weather = await weatherRes.json();

  // 2️⃣ Calculate distance using Google Directions API
  const result = await directionsService.route({
    origin: start,
    destination: destination,
    travelMode: google.maps.TravelMode.DRIVING
  });

  const distance_km = result.routes[0].legs[0].distance.value / 1000;
  const traffic_level = Math.floor(Math.random() * 5); // Replace with Google Traffic data if available

  // 3️⃣ Predict time using Flask AI
  const predictRes = await fetch('/predict', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      raining: weather.raining,
      distance: distance_km,
      hour: hour,
      traffic_level: traffic_level
    })
  });
  const prediction = await predictRes.json();

  // 4️⃣ Show route on map
  directionsRenderer.setDirections(result);

  document.getElementById('info').innerHTML = `
    <p>🌦 Weather: ${weather.weather}</p>
    <p>🛣 Distance: ${distance_km.toFixed(2)} km</p>
    <p>⏱ Estimated Time (AI Prediction): ${prediction.predicted_time} minutes</p>
  `;
  
}

window.onload = initMap;
