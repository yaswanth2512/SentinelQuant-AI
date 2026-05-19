#include "../include/Logger.h"
#include <chrono>
#include <ctime>

std::string get_current_time() {
    auto now = std::chrono::system_clock::now();
    std::time_t now_c = std::chrono::system_clock::to_time_t(now);
    char buf[20];
    strftime(buf, sizeof(buf), "%Y-%m-%d %H:%M:%S", std::localtime(&now_c));
    return std::string(buf);
}

Logger::Logger(const std::string& alert_file, const std::string& metrics_file)
    : alert_log_path(alert_file), metric_log_path(metrics_file), running(false) {
    pthread_mutex_init(&alert_mutex, nullptr);
    pthread_cond_init(&alert_cond, nullptr);
    pthread_mutex_init(&metric_mutex, nullptr);
    pthread_cond_init(&metric_cond, nullptr);
}

Logger::~Logger() {
    stop();
    pthread_mutex_destroy(&alert_mutex);
    pthread_cond_destroy(&alert_cond);
    pthread_mutex_destroy(&metric_mutex);
    pthread_cond_destroy(&metric_cond);
}

void Logger::start() {
    running = true;
    pthread_create(&alert_thread, nullptr, &Logger::alert_thread_func, this);
    pthread_create(&metric_thread, nullptr, &Logger::metric_thread_func, this);
    std::cout << "[C++ Engine] Logger threads started." << std::endl;
}

void Logger::stop() {
    if (!running) return;
    running = false;
    
    pthread_cond_signal(&alert_cond);
    pthread_cond_signal(&metric_cond);
    
    pthread_join(alert_thread, nullptr);
    pthread_join(metric_thread, nullptr);
}

void Logger::log_alert(const std::string& message) {
    pthread_mutex_lock(&alert_mutex);
    alert_queue.push(message);
    pthread_cond_signal(&alert_cond);
    pthread_mutex_unlock(&alert_mutex);
}

void Logger::log_metric(const std::string& message) {
    pthread_mutex_lock(&metric_mutex);
    metric_queue.push(message);
    pthread_cond_signal(&metric_cond);
    pthread_mutex_unlock(&metric_mutex);
}

void* Logger::alert_thread_func(void* arg) {
    Logger* logger = static_cast<Logger*>(arg);
    logger->process_alerts();
    return nullptr;
}

void* Logger::metric_thread_func(void* arg) {
    Logger* logger = static_cast<Logger*>(arg);
    logger->process_metrics();
    return nullptr;
}

void Logger::process_alerts() {
    std::ofstream file(alert_log_path, std::ios::app);
    while (running || !alert_queue.empty()) {
        pthread_mutex_lock(&alert_mutex);
        while (alert_queue.empty() && running) {
            pthread_cond_wait(&alert_cond, &alert_mutex);
        }
        
        if (!alert_queue.empty()) {
            std::string msg = alert_queue.front();
            alert_queue.pop();
            pthread_mutex_unlock(&alert_mutex);
            
            file << "[" << get_current_time() << "] [ALERT] " << msg << std::endl;
        } else {
            pthread_mutex_unlock(&alert_mutex);
        }
    }
}

void Logger::process_metrics() {
    std::ofstream file(metric_log_path, std::ios::app);
    while (running || !metric_queue.empty()) {
        pthread_mutex_lock(&metric_mutex);
        while (metric_queue.empty() && running) {
            pthread_cond_wait(&metric_cond, &metric_mutex);
        }
        
        if (!metric_queue.empty()) {
            std::string msg = metric_queue.front();
            metric_queue.pop();
            pthread_mutex_unlock(&metric_mutex);
            
            file << "[" << get_current_time() << "] [METRIC] " << msg << std::endl;
        } else {
            pthread_mutex_unlock(&metric_mutex);
        }
    }
}
