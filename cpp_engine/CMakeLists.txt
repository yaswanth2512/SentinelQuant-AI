cmake_minimum_required(VERSION 3.10)
project(SentinelQuantCPPEngine)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED True)

# Add pthread support
set(THREADS_PREFER_PTHREAD_FLAG ON)
find_package(Threads REQUIRED)

# Include directories
include_directories(include)

# Source files
set(SOURCES
    src/main.cpp
    src/Logger.cpp
    src/TcpServer.cpp
    src/MonitoringEngine.cpp
)

# Executable
add_executable(monitoring_engine ${SOURCES})
target_link_libraries(monitoring_engine Threads::Threads)
