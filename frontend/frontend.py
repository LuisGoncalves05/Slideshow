from livereload import Server

server = Server()
server.watch('.')
server.serve(port=8000, host='0.0.0.0', root='.')
