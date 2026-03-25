import socket as s# noqa: F401
import threading
import os
import pathlib
import argparse
import gzip

content_encoding_tokens = []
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
            f.write(body)
            socket.send(b"HTTP/1.1 201 Created\r\n\r\n")
            
            
def craft_response(request_line, headers, body):
    header_line = b"\r\n".join(list(headers.keys())[x] + b": "+ list(headers.values())[x] for x in range(len(headers.keys())))
    
        
    response = request_line + b"\r\n" + header_line + b"\r\n\r\n" + body
    return response
def compress(body):
    body = gzip.compress(body)
    return body
def parse_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", required=False)
    return parser.parse_args()
def router(socket):
    while True:
        gzip = False
        close = False
        data = socket.recv(1024)
        result = data.split(b" ")
        method, path = result[0], result[1]
        request_line = data.split(b"\r\n")[0]
        headers = parse_headers(data)
        print(headers)
        response_headers = {b"Content-Type": b"text/plain",
                            b"Content-Length": b""}
        
        if "accept-encoding" in headers:
            
            if headers["accept-encoding"]:
                encoding_schemes = headers["accept-encoding"].split(", ")
                if "gzip" in encoding_schemes:
                    response_headers[b"Content-Encoding"] = b"gzip"
                    gzip = True
        if "connection" in headers:
            if headers["connection"] == "close":
                response_headers[b"Connection"] = b"close"
                close = True
        response: bytes = b""
        if path == b"/":
            socket.send(b"HTTP/1.1 200 OK\r\n\r\n")
        elif path.startswith(b"/echo/"):
            echo_str = path.split(b"/")[-1]
            body = echo_str
            if gzip:
                body = compress(body)
            response_headers[b"Content-Length"] =  str(len(body)).encode()
            response = craft_response(b"HTTP/1.1 200 OK", response_headers, body)
            socket.send(response)
        elif path.startswith(b"/user-agent"):
            agent_str = headers["user-agent"].encode()
            body = agent_str
            if gzip:
                body = compress(body)
            response_headers[b"Content-Length"] = str(len(body)).encode()
            response = craft_response(b"HTTP/1.1 200 OK", response_headers, body)
            socket.send(response)
        elif path.startswith(b"/files/"):
            file_path = path.split(b"/", 2)[-1]
            parse_files(socket, data, file_path)
        else:
            socket.send(b"HTTP/1.1 404 Not Found\r\n\r\n")    
        print(response_headers)
        print(response)
        if close:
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
