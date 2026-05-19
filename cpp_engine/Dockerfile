# ============================================================
# SentinelQuant AI — C++ Engine Dockerfile
# ============================================================
FROM ubuntu:22.04

# Install build dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy C++ source code
COPY . /app

# Build the project
RUN mkdir build && cd build && cmake .. && make

# Run the monitoring engine
CMD ["./build/monitoring_engine", "9000"]
