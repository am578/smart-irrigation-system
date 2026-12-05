# Smart Irrigation System

An end-to-end IoT and Machine Learning smart irrigation project designed to monitor soil moisture in real time, visualize sensor trends on a web dashboard, and generate automated watering recommendations 30 minutes ahead.

## Overview

The system reads analog soil moisture data from an **ESP32-S3** microcontroller, streams the timestamped readings to **Firebase Realtime Database**, processes historical patterns using a **Random Forest** regression model in Python, and displays both rule-based status and AI watering decisions on an interactive web interface.

## Hardware Components

* **ESP32-S3** development board (Wi-Fi connectivity and analog-to-digital conversion)
* **Soil Moisture Sensor** (analog probe with LM393 comparator module)
* **Breadboard & Jumper Wires**

## Languages & Libraries

* **C / C++ (Arduino):** Microcontroller firmware for reading ADC moisture values and sending JSON payloads over Wi-Fi.
* **Python:** Data preprocessing, feature engineering, model training, and real-time inference using `pandas`, `numpy`, `scikit-learn` (`RandomForestRegressor`), and `joblib`.
* **HTML5, CSS3 & JavaScript (ES Modules):** Responsive RTL web dashboard integrated with the **Firebase JS SDK** and **Chart.js** for live data visualization.

## Tools & Platforms

* **Arduino IDE:** Writing, compiling, and flashing firmware onto the ESP32-S3.
* **PyCharm:** Developing and testing the machine learning training and prediction scripts.
* **Visual Studio Code:** Building and previewing the web monitoring dashboard.
* **Firebase Realtime Database:** Cloud NoSQL backend storing live sensor logs (`/readings`) and AI watering predictions (`/prediction`).
* **GitHub:** Version control and project documentation.
