from http.server import HTTPServer, BaseHTTPRequestHandler
import mysql.connecto
    
class ManejadorLista(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(b"<html><body><h1>Hola mundo</h1></body></html>")
        elif self.path == '/lista':
            
            self.generar_lista_alumnos()
        else:
            self.send_error(404, "Página no encontrada")
            
    def generar_lista_alumnos(self):
        try:
            conexion = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="mi_escuela"
            )
            cursor = conexion.cursor()
            cursor.execute("SELECT ID_ALUMNO, NOMBRE FROM ALUMNOS")
            resultados = cursor.fetchall()
            cursor.close()
            conexion.close()
        except Exception as e:
            self.send_error(500, f"Error de base de datos: {e}")
            return

        html = "<html><head><meta charset='utf-8'><title>Lista de Alumnos</title></head><body>"
        html += "<h1 style='color=blue;'>Alumnos de mi escuela</h1><ul>"
        tot = len(resultados)
        html +="<p>Total de alumnos:"+str(tot)+"</p>"
        for id_alumno, nombre in resultados:
            html += "<li>"+nombre+"</li>"
        html += "</ul></body></html>"
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
        
servidor = HTTPServer(('localhost', 8000), ManejadorLista)
print(" Servidor corriendo en http://localhost:8000")
print(" Prueba /lista para ver los alumnos")
servidor.serve_forever()