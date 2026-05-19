#ifndef MONITORINGENGINE_H
#define MONITORINGENGINE_H

#include "Logger.h"
#include "TcpServer.h"
#include <memory>

class MonitoringEngine {
public:
    MonitoringEngine(int port, const std::string& alert_file, const std::string& metric_file);
    ~MonitoringEngine();

    void start();
    void stop();
    void wait();

private:
    std::unique_ptr<Logger> logger;
    std::unique_ptr<TcpServer> tcp_server;
};

#endif // MONITORINGENGINE_H
