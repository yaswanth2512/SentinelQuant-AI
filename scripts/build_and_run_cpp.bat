@echo off
REM Cross-Platform Deployment Script (Windows) for SentinelQuant C++ Engine
REM Note: Requires CMake and a C++ compiler (like MSVC or MinGW)
echo Building C++ Monitoring Engine...
cd cpp_engine
if not exist build mkdir build
cd build
cmake ..
cmake --build . --config Release
echo Starting C++ Monitoring Engine...
Release\monitoring_engine.exe 9000
