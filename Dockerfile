# TODO: Use python:3.10-slim as base image
FROM python:3.10-slim

# TODO: Set working directory
WORKDIR /app

# TODO: Copy requirements.txt and install dependencies
COPY requirements.txt ./
RUN pip install -r requirements.txt 

# TODO: Copy app.py
COPY app.py ./
EXPOSE 8080

# TODO: Command to run the app
CMD python3 app.py

