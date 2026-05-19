#include "../include/MonitoringEngine.h"
#include <iostream>
#include <unistd.h>

MonitoringEngine::MonitoringEngine(int port, const std::string& alert_file, const std::string& metric_file) {
    logger = std::make_unique<Logger>(alert_file, metric_file);
    tcp_server = std::make_unique<TcpServer>(port, logger.get());
}

MonitoringEngine::~MonitoringEngine() {
    stop();
}

void MonitoringEngine::start() {
    std::cout << "[C++ Engine] Starting SentinelQuant Monitoring Engine..." << std::endl;
    logger->start();
    tcp_server->start();
    std::cout << "[C++ Engine] SentinelQuant Monitoring Engine is running." << std::endl;
}

void MonitoringEngine::stop() {
    std::cout << "[C++ Engine] Stopping SentinelQuant Monitoring Engine..." << std::endl;
    tcp_server->stop();
    logger->stop();
}

void MonitoringEngine::wait() {
    // Keep main thread alive
    while (true) {
        sleep(1); 
    }
}
