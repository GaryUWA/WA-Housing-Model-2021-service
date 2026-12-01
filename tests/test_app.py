import pytest

from src.app import app

# Collingwood Heights (SAL50312) from wa_rent_suburbs_2021.gpkg; actual median rent $323/week
VALID_INPUT = {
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
    "log_pop_density": 5.5254,
}

# Invalid inputs and the start of the error message each should return
INVALID_CASES = [
    ({k: v for k, v in VALID_INPUT.items() if k != "hh_income"}, "Missing features"),
    ({**VALID_INPUT, "extra": 1}, "Unknown features"),
    ({**VALID_INPUT, "hh_income": "high"}, "hh_income must be a number"),
    ({**VALID_INPUT, "hh_income": 99999}, "hh_income must be between"),
]


@pytest.fixture
def client():
    """Create a Flask test client."""
    return app.test_client()


def test_health(client):
    """Health check returns ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_predict_valid(client):
    """A valid suburb profile returns a positive whole-dollar rent."""
    response = client.post("/predict", json=VALID_INPUT)
    rent = response.get_json()["predicted_rent"]
    assert response.status_code == 200
    assert isinstance(rent, int) and rent > 0


@pytest.mark.parametrize("data, message", INVALID_CASES)
def test_predict_invalid(client, data, message):
    """Invalid input returns a 400 naming the problem."""
    response = client.post("/predict", json=data)
    assert response.status_code == 400
    assert response.get_json()["error"].startswith(message)


def test_predict_not_json(client):
    """A body that isn't JSON returns a 400."""
    response = client.post("/predict", data="not json")
    assert response.status_code == 400
    