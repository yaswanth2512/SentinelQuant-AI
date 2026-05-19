#ifndef TCPSERVER_H
#define TCPSERVER_H

#include <string>
#include <pthread.h>

class Logger;

class TcpServer {
public:
    TcpServer(int port, Logger* logger);
    ~TcpServer();

    void start();
    void stop();

private:
    static void* server_thread_func(void* arg);
    static void* client_thread_func(void* arg);
    void run_server();
    void handle_client(int client_socket);

    int server_port;
    int server_fd;
    bool running;
    pthread_t server_thread;
    Logger* logger_ref;
};

#endif // TCPSERVER_H
