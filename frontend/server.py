#!/usr/bin/env python3
"""
SERVIDOR FRONTEND SIMPLES - Para visualizar resultados da extração
"""

import http.server
import socketserver
import os
import json
from pathlib import Path

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_GET(self):
        if self.path == '/':
            self.path = '/index.html'
        elif self.path.startswith('/extracted_data_mcp/'):
            # Servir arquivos de dados do diretório pai
            data_path = Path('../' + self.path[1:])
            if data_path.exists():
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                with open(data_path, 'r', encoding='utf-8') as f:
                    self.wfile.write(f.read().encode())
                return
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b'Data not found')
                return
        
        return super().do_GET()

def start_server(port=8000):
    """Iniciar servidor local"""
    frontend_dir = Path(__file__).parent
    os.chdir(frontend_dir)
    
    print(f"🚀 Iniciando servidor em http://localhost:{port}")
    print(f"📁 Servindo arquivos de: {frontend_dir}")
    print("🎯 Acesse http://localhost:8000 para ver os resultados")
    print("⏹️  Pressione Ctrl+C para parar")
    
    with socketserver.TCPServer(("", port), CustomHTTPRequestHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Servidor parado")

if __name__ == "__main__":
    start_server()