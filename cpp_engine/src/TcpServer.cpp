#include "../include/TcpServer.h"
#include "../include/Logger.h"
#include <iostream>
#include <vector>
#include <cstring>
#include <unistd.h>
#include <sys/socket.h>
#include <netinet/in.h>

struct ClientArgs {
    int socket;
    TcpServer* server;
};

TcpServer::TcpServer(int port, Logger* logger) : server_port(port), running(false), logger_ref(logger), server_fd(-1) {}

TcpServer::~TcpServer() {
    stop();
}

void TcpServer::start() {
    running = true;
    pthread_create(&server_thread, nullptr, &TcpServer::server_thread_func, this);
    std::cout << "[C++ Engine] TCP Server thread started on port " << server_port << std::endl;
}

void TcpServer::stop() {
    if (!running) return;
    running = false;
    if (server_fd != -1) {
        close(server_fd);
    }
    pthread_join(server_thread, nullptr);
}

void* TcpServer::server_thread_func(void* arg) {
    TcpServer* server = static_cast<TcpServer*>(arg);
    server->run_server();
    return nullptr;
}

void TcpServer::run_server() {
    server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd == 0) {
        std::cerr << "Socket creation failed" << std::endl;
        return;
    }

    int opt = 1;
    if (setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR | SO_REUSEPORT, &opt, sizeof(opt))) {
        std::cerr << "Setsockopt failed" << std::endl;
        return;
    }

    struct sockaddr_in address;
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = INADDR_ANY;
    address.sin_port = htons(server_port);

    if (bind(server_fd, (struct sockaddr*)&address, sizeof(address)) < 0) {
        std::cerr << "Bind failed" << std::endl;
        return;
    }

    if (listen(server_fd, 10) < 0) {
        std::cerr << "Listen failed" << std::endl;
        return;
    }

    std::cout << "[C++ Engine] TCP Server listening for Python connections..." << std::endl;

    while (running) {
        int addrlen = sizeof(address);
        int client_socket = accept(server_fd, (struct sockaddr*)&address, (socklen_t*)&addrlen);
        
        if (client_socket < 0) {
            if (running) std::cerr << "Accept failed" << std::endl;
            continue;
        }

        pthread_t client_thread;
        ClientArgs* args = new ClientArgs{client_socket, this};
        pthread_create(&client_thread, nullptr, &TcpServer::client_thread_func, args);
        pthread_detach(client_thread); // Don't block waiting for client to finish
    }
}

void* TcpServer::client_thread_func(void* arg) {
    ClientArgs* args = static_cast<ClientArgs*>(arg);
    args->server->handle_client(args->socket);
    delete args;
    return nullptr;
}

void TcpServer::handle_client(int client_socket) {
    char buffer[1024] = {0};
    while (running) {
        int valread = read(client_socket, buffer, 1024);
        if (valread <= 0) break; // Client disconnected or error
        
        std::string message(buffer, valread);
        
        // Simple routing based on prefix
        if (message.find("ALERT:") == 0) {
            logger_ref->log_alert(message.substr(6)); // Strip "ALERT:"
        } else if (message.find("METRIC:") == 0) {
            logger_ref->log_metric(message.substr(7)); // Strip "METRIC:"
        } else {
            logger_ref->log_metric("UNKNOWN: " + message);
        }
        
        // Send ACK back to Python client
        const char* ack = "ACK\n";
        send(client_socket, ack, strlen(ack), 0);
        
        memset(buffer, 0, sizeof(buffer));
    }
    close(client_socket);
}
