# California House Price Prediction

### Wanna use it ?
```
"https://callifornia-house-price-pred.streamlit.app/"
```

A Docker-ready house-price application with two services:

- **FastAPI backend**: loads the private `random_forest.pkl` model and provides predictions. The backend is already deployed in `AWS EC2` in `Docker` container.
- **Streamlit frontend**: collects inputs, calls the backend, shows the estimated price, and displays the selected latitude/longitude on a map.

The saved model is deliberately excluded from Git. It is only mounted into the backend container at runtime.

## Model inputs

The supplied Random Forest model expects these five fields:

| Field | Description |
| --- | --- |
| `median_income` | Income in the California Housing dataset's tens-of-thousands-of-dollars unit |
| `housing_median_age` | Median age of housing in the area |
| `total_rooms` | Total rooms in the area/block group |
| `longitude` | California longitude |
| `latitude` | California latitude |

## Project layout

```text
backend/app/main.py          FastAPI in AWS EC2
frontend/app.py              Streamlit UI
Dockerfile                   Multi-stage image for both services
docker-compose.yml           Starts backend and frontend together
notebooks/random_forest.pkl  Private model (not committed)
```

## Run with Docker (recommended) in Local

### Prerequisites

- Docker Desktop is installed and running.
- `notebooks/random_forest.pkl` is present locally. Do not add it to Git.

From the project root, run:

```powershell
docker compose up --build
```

Then open:

- Frontend: <http://localhost:8501>
- API documentation: <http://localhost:8000/docs>
- Health check: <http://localhost:8000/health>

Stop the services with `Ctrl+C`. To remove the containers afterwards:

```powershell
docker compose down
```

The compose configuration mounts the model read-only at `/app/models/random_forest.pkl`; it does not copy the model into the Docker image.

## API usage

`POST /predict`

```json
{
  "median_income": 3.87,
  "housing_median_age": 29,
  "total_rooms": 2636,
  "longitude": -119.57,
  "latitude": 35.63
}
```

Example response:

```json
{
  "predicted_house_price": 205000.0,
  "currency": "USD"
}
```

## Run without Docker in Local

Install the backend dependencies and start the API:

```powershell
pip install -r requirements-backend.txt
$env:MODEL_PATH = "notebooks/random_forest.pkl"
uvicorn backend.app.main:app --reload
```

In a second terminal, install and run the frontend:

```powershell
pip install -r requirements-frontend.txt
$env:BACKEND_URL = "http://localhost:8000"
streamlit run frontend/app.py
```

## Keeping the model private

`.gitignore` and `.dockerignore` exclude `*.pkl` and `*.joblib`. Confirm this before committing:
