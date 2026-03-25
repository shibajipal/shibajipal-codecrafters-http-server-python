import socket as s# noqa: F401
import threading
def parse_headers(data: bytes):
    headers = {}
    header_lines = data.decode().split("\r\n")
    for line in header_lines:
        if ":" in line:
            header, header_value = line.split(":", 1)
            headers[header.strip().lower()] = header_value.strip()
    return headers

def router(socket):
    data = socket.recv(256)
    result = data.split(b" ")
    method, path = result[0], result[1]
    headers = parse_headers(data)
    response: bytes = b""
    if path == b"/":
        socket.send(b"HTTP/1.1 200 OK\r\n\r\n")
    elif path.startswith(b"/echo/"):
        echo_str = path.split(b"/")[-1]
        socket.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: " + str(len(echo_str)).encode() + b"\r\n\r\n" + echo_str)
    elif path.startswith(b"/user-agent"):
        agent_str = headers["user-agent"]
        socket.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: "+str(len(agent_str)).encode() + b"\r\n\r\n" + agent_str.encode())
    else:
        socket.send(b"HTTP/1.1 404 Not Found\r\n\r\n")    
        
    socket.close()
def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    
    print("hey")
    server_socket = s.create_server(("localhost", 4221))
    while True:
        socket, address = server_socket.accept() # wait for client
        print(f"connected successfully at {address}")
        threading.Thread(target=router, args=(socket,)).start()
        
    

if __name__ == "__main__":
    main()
