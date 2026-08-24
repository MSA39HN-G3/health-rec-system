# Use an official lightweight Python image
FROM python:3.13-rc-alpine

RUN apk update
RUN apk add build-base python3-dev gfortran g++ openblas-dev lapack-dev pkgconf musl-dev

# Set the working directory inside the container
WORKDIR /app

# # Copy dependency records first to leverage Docker caching
COPY requirements.txt .

# # Install dependencies if you have any listed
RUN pip install --no-cache-dir -r requirements.txt

# # Copy the rest of your local application files
# COPY . .

# # Specify the command to execute your application
# CMD ["python", "app.py"]