"""SentinelQuant AI — TCP IPC Client for C++ Engine"""
import socket
import json
from loguru import logger

class CppIpcClient:
    def __init__(self, host="127.0.0.1", port=9000):
        self.host = host
        self.port = port
        self.sock = None

    def connect(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(2.0)
            self.sock.connect((self.host, self.port))
            logger.debug(f"Connected to C++ IPC server at {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.warning(f"Failed to connect to C++ IPC server: {e}")
            self.sock = None
            return False

    def send_message(self, message: str) -> bool:
        if not self.sock:
            if not self.connect():
                return False
        
        try:
            self.sock.sendall(message.encode('utf-8'))
            # Wait for ACK
            ack = self.sock.recv(1024)
            return True
        except Exception as e:
            logger.error(f"Error sending message to C++ engine: {e}")
            self.sock = None
            return False

    def send_alert(self, alert_data: dict) -> bool:
        msg = f"ALERT:{json.dumps(alert_data)}"
        return self.send_message(msg)

    def send_metric(self, metric_name: str, value: float) -> bool:
        msg = f"METRIC:{metric_name}={value}"
        return self.send_message(msg)

    def close(self):
        if self.sock:
            self.sock.close()
            self.sock = None
