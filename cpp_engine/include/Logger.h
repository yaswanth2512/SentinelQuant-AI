#ifndef LOGGER_H
#define LOGGER_H

#include <string>
#include <queue>
#include <pthread.h>
#include <fstream>
#include <iostream>

class Logger {
public:
    Logger(const std::string& alert_file, const std::string& metrics_file);
    ~Logger();

    void log_alert(const std::string& message);
    void log_metric(const std::string& message);

    void start();
    void stop();

private:
    static void* alert_thread_func(void* arg);
    static void* metric_thread_func(void* arg);

    void process_alerts();
    void process_metrics();

    std::string alert_log_path;
    std::string metric_log_path;

    std::queue<std::string> alert_queue;
    std::queue<std::string> metric_queue;

    pthread_mutex_t alert_mutex;
    pthread_cond_t alert_cond;

    pthread_mutex_t metric_mutex;
    pthread_cond_t metric_cond;

    pthread_t alert_thread;
    pthread_t metric_thread;

    bool running;
};

#endif // LOGGER_H
