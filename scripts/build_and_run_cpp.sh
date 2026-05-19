#!/bin/bash
# Cross-Platform Deployment Script (Linux/macOS) for SentinelQuant C++ Engine
echo "Building C++ Monitoring Engine..."
cd cpp_engine
mkdir -p build
cd build
cmake ..
make
echo "Starting C++ Monitoring Engine..."
./monitoring_engine 9000
