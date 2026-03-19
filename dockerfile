# Step 1: Use an official Python runtime as a parent image
FROM python:3.9-slim

# Step 2: Set the working directory in the container
WORKDIR /app

# Step 3: Copy the requirements file into the container
COPY requirements.txt .

# Step 4: Install any needed packages
RUN pip install --no-cache-dir -r requirements.txt

# Step 5: Copy the rest of your application code
# This includes your .py files, model.pkl, and scaler.pkl
COPY . .

# Step 6: Expose the port Streamlit runs on
EXPOSE 8501

# Step 7: Run the application
# We use Streamlit as the entry point since it connects to your FastAPI logic
# CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]

CMD ["sh", "start.sh"]