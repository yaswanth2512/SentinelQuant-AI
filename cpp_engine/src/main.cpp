#include "../include/MonitoringEngine.h"
#include <iostream>
#include <csignal>
#include <cstdlib>

MonitoringEngine* global_engine = nullptr;

void signal_handler(int signal) {
    std::cout << "\n[C++ Engine] Received interrupt signal (" << signal << "). Shutting down gracefully...\n";
    if (global_engine) {
        global_engine->stop();
    }
    exit(signal);
}

int main(int argc, char* argv[]) {
    // Register signal handlers for graceful shutdown
    std::signal(SIGINT, signal_handler);
    std::signal(SIGTERM, signal_handler);

    int port = 9000; // Default IPC port
    std::string alert_log = "cpp_alerts.log";
    std::string metric_log = "cpp_metrics.log";

    // Optional override from arguments
    if (argc >= 2) port = std::atoi(argv[1]);

    std::cout << "==========================================\n";
    std::cout << " SentinelQuant C++ Monitoring Daemon \n";
    std::cout << "==========================================\n";

    MonitoringEngine engine(port, alert_log, metric_log);
    global_engine = &engine;

    engine.start();
    engine.wait();

    return 0;
}
