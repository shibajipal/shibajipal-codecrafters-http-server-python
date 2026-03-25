import socket as s# noqa: F401


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    
    print("hey")
    server_socket = s.create_server(("localhost", 4221))
    socket, address = server_socket.accept() # wait for client
    print(f"connected successfully at {address}")
    result = socket.recv(256).split(b" ")
    method, path, = result[0], result[1]
    if path == b"/":
        socket.send(b"HTTP/1.1 200 OK\r\n\r\n")
    elif path.startswith(b"/echo/"):
        echo_str = path.split(b"/")[-1]
        socket.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: " + str(len(echo_str)).encode() + b"\r\n\r\n" + echo_str.encode())
    else:
        socket.send(b"HTTP/1.1 404 Not Found\r\n\r\n")
        

if __name__ == "__main__":
    main()
