import socket as s# noqa: F401
import threading
import os
import pathlib
import argparse
def parse_headers(data: bytes):
    headers = {}
    header_lines = data.decode().split("\r\n")
    for line in header_lines:
        if ":" in line:
            header, header_value = line.split(":", 1)
            headers[header.strip().lower()] = header_value.strip()
    return headers
def parse_files(socket, data, endpoint):
    print(data.split(b"\r\n"))
    method = data.split(b"\r\n")[0].split(b" ")[0]
    body = data.split(b"\r\n")[-1]
    print(body)
    file_name = endpoint.decode("utf-8")
    local_file_path = pathlib.Path(os.getcwd(), file_name)
    if method == b"GET":
        if local_file_path.exists():
            with open(local_file_path, "rb") as f:
                content = f.read()
                socket.send(b"HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: " + str(len(content)).encode() + b"\r\n\r\n"+content)
        else:
            socket.send(b"HTTP/1.1 404 Not Found\r\n\r\n")
    elif method == b"POST":
        with open(local_file_path, "wb") as f:
            f.writelines(body)
            socket.send(b"HTTP/1.1 201 Created\r\n\r\n")
            
            
    
def parse_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", required=False)
    return parser.parse_args()
def router(socket):
    data = socket.recv(1024)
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
    elif path.startswith(b"/files/"):
        file_path = path.split(b"/", 2)[-1]
        parse_files(socket, data, file_path)
    else:
        socket.send(b"HTTP/1.1 404 Not Found\r\n\r\n")    
        
    socket.close()
def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    
    print("hey")
    args = parse_arguments()
    directory = args.directory
    if directory:
        os.chdir(directory)
    server_socket = s.create_server(("localhost", 4221))
    while True:
        socket, address = server_socket.accept() # wait for client
        print(f"connected successfully at {address}")
        threading.Thread(target=router, args=(socket,)).start()
        
    

if __name__ == "__main__":
    main()
