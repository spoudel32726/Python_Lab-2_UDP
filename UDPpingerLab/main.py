# Single codebase for UDP Pinger Lab: Auto-runs both server (in thread) and client if no args.
# Usage:
#   python UDPPinger.py          # Runs server in background thread, then client (for easy testing)
#   python UDPPinger.py server   # Runs only the server
#   python UDPPinger.py client   # Runs only the client (assumes server running separately)

import argparse
import random
import sys
import threading
import time
from socket import *


def run_server():
    """Run the UDP Ping server."""
    # Create a UDP socket
    # Notice the use of SOCK_DGRAM for UDP packets
    serverSocket = socket(AF_INET, SOCK_DGRAM)
    # Assign IP address and port number to socket
    serverSocket.bind(('', 12000))

    print("Server started, listening on port 12000...")

    while True:
        # Generate random number in the range of 0 to 10
        rand = random.randint(0, 10)
        # Receive the client packet along with the address it is coming from
        message, address = serverSocket.recvfrom(1024)
        # Capitalize the message from the client
        message = message.upper()
        # If rand is less than 4, we consider the packet lost and do not respond
        if rand < 4:
            continue
        # Otherwise, the server responds
        serverSocket.sendto(message, address)


def run_client():
    """Run the UDP Ping client."""
    # Server details
    serverHost = '127.0.0.1'  # Change to remote IP if testing across machines
    serverPort = 12000

    # Create UDP socket
    clientSocket = socket(AF_INET, SOCK_DGRAM)

    # Set timeout to 1 second
    clientSocket.settimeout(1.0)

    for sequence in range(1, 11):
        # Record start time
        startTime = time.time()

        # Format the ping message
        pingMessage = f"Ping {sequence} {startTime}"

        # Send the message
        clientSocket.sendto(pingMessage.encode(), (serverHost, serverPort))

        try:
            # Receive response
            modifiedMessage, serverAddress = clientSocket.recvfrom(1024)

            # Calculate RTT
            endTime = time.time()
            rtt = endTime - startTime

            # Print response and RTT
            print(modifiedMessage.decode())
            print(f"RTT: {rtt:.6f} seconds\n")

        except timeout:
            print("Request timed out\n")

    # Close the socket
    clientSocket.close()
    print("Client finished sending 10 pings.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UDP Pinger: Server or Client")
    parser.add_argument("mode", choices=["server", "client"], nargs="?",
                        help="Run as server or client (omit for auto both)")
    args = parser.parse_args()

    if args.mode == "server":
        run_server()
    elif args.mode == "client":
        run_client()
    else:
        # Auto-run both: server in daemon thread, then client
        server_thread = threading.Thread(target=run_server)
        server_thread.daemon = True
        server_thread.start()
        time.sleep(1)  # Brief pause to let server bind to port
        run_client()