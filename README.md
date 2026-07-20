# California House Price Prediction

A Docker-ready house-price application with two services:

- **FastAPI backend**: loads the private `random_forest.pkl` model and provides predictions.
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
backend/app/main.py          FastAPI API
frontend/app.py              Streamlit UI
Dockerfile                   Multi-stage image for both services
docker-compose.yml           Starts backend and frontend together
notebooks/random_forest.pkl  Private model (not committed)
```

## Run with Docker (recommended)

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

PowerShell example:

```powershell
$body = @{ median_income = 3.87; housing_median_age = 29; total_rooms = 2636; longitude = -119.57; latitude = 35.63 } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8000/predict -Method Post -ContentType 'application/json' -Body $body
```

## Run without Docker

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

```powershell
git status --ignored
```

Do not force-add the model file. For deployment, use a secure volume mount, secret storage, or object-storage download at container startup rather than committing the model to the repository.

## Deploy the frontend on Streamlit Community Cloud

Streamlit Community Cloud deploys the **frontend only**. It cannot call `localhost:8000`, because its servers run separately from your computer and Docker container.

1. Deploy the FastAPI Docker service to a public HTTPS host first, and keep `random_forest.pkl` in that host's private volume, secret storage, or object storage. Do not commit the model to GitHub.
2. Copy its public API URL, for example `https://your-api.example.com`. Confirm `https://your-api.example.com/health` returns `{"status":"ok"}`.
3. Push this project to GitHub. The model remains excluded by `.gitignore`.
4. Go to [Streamlit Community Cloud](https://share.streamlit.io), sign in with GitHub, and select **Create app**.
5. Select the repository and branch, and use `frontend/app.py` as the entrypoint file. Community Cloud will use `frontend/requirements.txt`.
6. In **Advanced settings** → **Secrets**, enter:

   ```toml
   BACKEND_URL = "https://your-api.example.com"
   ```

7. Deploy. The app will be available on a `streamlit.app` URL.

The frontend uses this secret as its API URL. Do not set it to `http://localhost:8000` in Community Cloud.
