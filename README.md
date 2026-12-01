# WA-Housing-Model-2021-service

## Project Overview
A small Flask API that serves the WA suburb rent model: send a suburb's profile and it returns the predicted median weekly rent.

This is the second part of a three-repository portfolio project:
1. **`WA-Housing-Model-2021-analysis`:** data preparation, analysis and model training.
2. **`WA-Housing-Model-2021-service` (this repo):** a Flask API, run with Gunicorn in Docker, that serves the trained model.
3. **`WA-Housing-Model-2021-dashboard`:** a Streamlit dashboard for exploring rents and testing scenarios.

**How the repos fit together:**
* **Run locally:** run this service in Docker alongside the dashboard, and the dashboard gets its predictions from the API. This shows the full setup working end to end.
* **Live dashboard:** the version on Streamlit Cloud runs on its own and doesn't need this service.

*The model uses the 2021 ABS Census and describes rents at that time, not current market conditions.*

## Tech Stack
* **Web framework:** [Flask](https://flask.palletsprojects.com)
* **Production server:** [Gunicorn](https://gunicorn.org)
* **Model:** [scikit-learn](https://scikit-learn.org) Random Forest, loaded with [joblib](https://joblib.readthedocs.io)
* **Containerisation:** [Docker](https://www.docker.com)
* **Testing:** [pytest](https://pytest.org)

## The Model
The model is trained in the analysis repo and published as Release [`model-v2`](https://github.com/GaryUWA/WA-Housing-Model-2021-analysis/releases/tag/model-v2). It isn't stored in this repo: `src/download_model.py` downloads it into `models/`, and the Docker build runs this automatically.

* **`rent_model.joblib`:** a Random Forest fitted on 611 WA suburbs.
* **`model_info.json`:** the feature order, each feature's observed range, the cross-validation scores and the library versions.

Under spatial cross-validation the model's predictions are off by about \$35/week on average (R² 0.77).

## API

### `GET /health`
Confirms the service is running.

```json
{"status": "ok"}
```

### `POST /predict`
Takes all 16 features of a suburb profile as JSON and returns the predicted median weekly rent in \$/week.

| Feature | Meaning |
|---|---|
| `hh_income` | Median weekly household income (\$) |
| `pct_flat` | Share of occupied dwellings that are flats/apartments (0–1) |
| `pct_semi` | Share that are semi-detached/townhouses (0–1) |
| `pct_unoccupied` | Share of private dwellings unoccupied (0–1) |
| `avg_bedrooms` | Average bedrooms per dwelling |
| `pct_rented` | Share of households renting (0–1) |
| `pct_social_rent` | Share of rentals that are state or community housing (0–1) |
| `vehicles_per_dwelling` | Average vehicles per dwelling |
| `pct_degree` | Share of people 15+ with a bachelor degree or higher (0–1) |
| `unemployment_rate` | Unemployment rate (%, 0–100) |
| `pct_moved_1yr` | Share who lived at a different address one year ago (0–1) |
| `pct_public_transport` | Share of commuters using train/bus/ferry/tram (0–1) |
| `median_age` | Median age (years) |
| `avg_household_size` | Average people per household |
| `dist_cbd_km` | Distance from suburb centre to Perth CBD (km) |
| `log_pop_density` | log(1 + persons per km²) |

**Example request** (Collingwood Heights, Albany):
```json
{
    "hh_income": 1509.0,
    "pct_flat": 0.0,
    "pct_semi": 0.0157,
    "pct_unoccupied": 0.1371,
    "avg_bedrooms": 3.3083,
    "pct_rented": 0.2205,
    "pct_social_rent": 0.0893,
    "vehicles_per_dwelling": 2.0161,
    "pct_degree": 0.1484,
    "unemployment_rate": 3.2,
    "pct_moved_1yr": 0.1398,
    "pct_public_transport": 0.018,
    "median_age": 40.0,
    "avg_household_size": 2.5,
    "dist_cbd_km": 385.4711,
    "log_pop_density": 5.5254
}
```

**Response:**
```json
{"predicted_rent": 321}
```

Collingwood Heights' actual median rent was \$323/week. It was in the training data, so this example shows how the API works rather than how accurate the model is.

**Errors:** invalid input returns HTTP 400 with a message naming the problem, for example:
* the body isn't a JSON object
* a feature is missing, or an unknown feature is included
* a value isn't a number
* a value is outside the range seen in the training data (the Random Forest can't predict reliably beyond it)

```json
{"error": "hh_income must be between 479.0 and 4672.0."}
```

## Getting Started (Reproducibility)
Clone the repository:
```bash
git clone https://github.com/GaryUWA/WA-Housing-Model-2021-service.git
cd WA-Housing-Model-2021-service
```

### Option 1: Docker (recommended)
Make sure [Docker Desktop](https://www.docker.com/products/docker-desktop/) is installed and running.

1.  **Build the image** (this also downloads the model):
    ```bash
    docker build -t whm-service .
    ```

2.  **Run the container:**
    ```bash
    docker run -p 5000:5000 whm-service
    ```

3.  **Check it's running:** open `http://localhost:5000/health`.

### Option 2: Local development
Requires Python 3.12 (3.11+ supported).

1.  **Create and activate a virtual environment:**
    ```bash
    python -m venv .venv
    source .venv/scripts/activate # Windows
    # source .venv/bin/activate # macOS/Linux
    ```

2.  **Install dependencies and download the model:**
    ```bash
    pip install -r requirements.txt
    python src/download_model.py
    ```

3.  **Run the app:**
    ```bash
    flask --app src/app run
    ```
    This uses Flask's development server. Gunicorn doesn't run on Windows, so it's only used inside Docker.

### Running the tests
With the virtual environment active and the model downloaded:
```bash
python -m pytest
```

## Version History
* **v2 (2026):** serves the suburb rent model from the analysis repo's Release `model-v2`, with input validation, tests and a non-root Docker image.
* **v1 (2026):** served the housing stress index model, preserved under the tag [`v1-stress-index`](https://github.com/GaryUWA/WA-Housing-Model-2021-service/tree/v1-stress-index).

## Disclaimer
This project is for **educational and portfolio purposes only**. It uses official data from the [Australian Bureau of Statistics (ABS)](https://www.abs.gov.au/), but the predictions are independent and should not be used for real-estate investment, financial advice or policy decisions.

## Attribution & Licence
* **Code:** licensed under the [MIT License](./LICENSE).
* **Data:** Census data © Australian Bureau of Statistics, used under the [Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

## Author
* **Zain Zabidi** - Data Science Graduate (UWA)
