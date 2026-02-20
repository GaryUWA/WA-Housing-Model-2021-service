# WA-Housing-Model-2021-service

## Project Overview
This repository contains the **API Microservice** for the WA Housing Model Project. It serves as the production inference layer, hosting a trained Random Forest Regressor to provide real-time Housing Stress Index predictions based on 2021 ABS Census features.

This project demonstrates a containerised "Production-Ready" approach to machine learning deployment:
1. **`WA-Housing-Model-2021-analysis`**: Data ETL, Geospatial Wrangling, and Model Training.
2. **`WA-Housing-Model-2021-service` (Current Repo)**: Flask API microservice containerised with Docker and Gunicorn.
3. **`WA-Housing-Model-2021-dashboard`**: Streamlit interactive dashboard for real-time scenario simulation.

## Tech Stack
* **Web Framework**: [Flask](https://flask.palletsprojects.com) (RESTful API Development)
* **Production Server**: [Gunicorn](https://gunicorn.org) (WSGI HTTP Server)
* **Machine Learning**: [Scikit-Learn](https://scikit-learn.org) (Model inference and feature scaling)
* **Containerisation**: [Docker](https://www.docker.com) (OS-level virtualisation)

## API Documentation
The service exposes the trained model artifacts (`.joblib`) to calculate a predicted Housing Stress Index.

### Endpoints
* **`GET /health`**: Verifies service status and confirms model artifacts are loaded.
* **`POST /predict`**: Accepts a JSON payload of 7 demographic features and returns a numerical stress index.

**Example Request Payload:**
```json
{
    "avg_weekly_income": 1800,
    "avg_weekly_mortgage": 500,
    "avg_weekly_rent": 400,
    "mining_concentration_ratio": 0.05,
    "unemployment_rate": 4.2,
    "avg_household_size": 2.5,
    "income_rent_gap": 1400
}
```

## Getting Started (Reproducibility)

To get started, first clone the repository:
```bash
git clone https://github.com/GaryUWA/WA-Housing-Model-2021-service.git
cd WA-Housing-Model-2021-service
```

### Option 1: Running with Docker (Recommended)
Ensure you have [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running:

1.  **Build the image:**
    ```bash
    docker build -t whm-service .
    ```

2.  **Run the container:**
    ```bash
    docker run -p 5000:5000 whm-service
    ```

3.  **Access the API**: Test the health check at `http://localhost:5000/health`

### Option 2: Running Locally (Development)

1.  **Setup Environment:**
    ```bash
    python -m venv .venv
    source .venv/scripts/activate # Windows
    # source .venv/bin/activate # macOS/Linux
    pip install -r requirements.txt
    ```

2.  **Configure Environment Variables:**
    ```bash
    cp .env.example .env
    # Edit .env if you need to change the default PORT or MODEL_PATH
    ```

3.  **Run the app:**
    ```bash
    python src/app.py
    ```

## Disclaimer
This project is for **educational and portfolio purposes only**. The API serves independent calculations based on 2021 ABS Census data and should not be used for financial planning, real-estate investment, or policy decisions. Development was AI-assisted by Gemini for framework scaffolding, rapid development, and debugging; no sensitive information from the ABS datasets were shared with the AI during this process.

## Attribute & License
This project is under the [MIT License](./LICENSE)

## Author
* **Zain Zabidi** - Data Science Graduate (UWA)