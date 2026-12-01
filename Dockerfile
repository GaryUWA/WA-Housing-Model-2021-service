# Use the Python version the model was saved with
FROM python:3.12-slim

# Set the working directory inside the container
WORKDIR /app

# Install dependencies first so Docker can cache this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY . .

# Download the model from the analysis repo's Release
RUN python src/download_model.py

# Run as a non-root user
RUN useradd --create-home appuser
USER appuser

# Expose the port Gunicorn listens on
EXPOSE 5000

# Run the app with Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "src.app:app"]
