from http.server import HTTPServer, BaseHTTPRequestHandler
import mysql.connector
import os
import datetime
from urllib.parse import parse_qsl

class Manejador(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/static/'):
            self.gestionar_Archivos_Estaticos()
            return 
            
        if self.path == '/':
            with open("plantilla.html", "r", encoding="utf-8") as f:
                contenido_html = f.read()
            
            bienvenida = """
            <div style='text-align: center; padding: 40px; background: #ffffff; border: 1px solid #000000; border-radius: 8px;'>
                <h2 style='font-family: Arial, sans-serif;'>Instituto el obraje</h2>
                <p style='color: #555555; font-size: 16px;'>Selecciona una opción del menú superior:v.</p>
            </div>
            """
            ahora = datetime.datetime.now().strftime("%d-%m-%Y | %H:%M")
            html_final = contenido_html.replace("{{CUERPO}}", bienvenida).replace("{{PIE}}", str(ahora))
            
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html_final.encode('utf-8'))
            return

        elif self.path == '/alumnos':
            self.generar_lista_alumnos()
            
        elif self.path == '/registroAlumno':
            self.registrar_alumno()
            
        elif self.path == '/registroProfesor':
            self.registrar_profesor()
            
        elif self.path == '/registroMateria':
            self.registrar_materia()
            
        elif self.path == '/profesores':
            self.generar_lista_profesores()
            
        elif self.path == '/materias':
            self.generar_lista_materias()
            
        else:
            self.send_error(404, "Página no encontrada")
            
    def do_POST(self):
        if self.path == '/guardarAlumno':
            self.guardarAlumno()
            
        elif self.path == '/guardarProfesor':
            self.guardarProfesor()
            
        elif self.path == '/guardarMateria':
            self.guardarMateria()
            
        else:
            self.send_error(404, "Ruta de envío no encontrada")

    def gestionar_Archivos_Estaticos(self):
        try:
            ruta_archivo = self.path[1:] 
            with open(ruta_archivo, 'rb') as file:
                self.send_response(200)
                if ruta_archivo.endswith('.css'):
                    self.send_header('Content-type', 'text/css')
                elif ruta_archivo.endswith('.png'):
                    self.send_header('Content-type', 'image/png')
                self.end_headers()
                self.wfile.write(file.read())
                return
        except FileNotFoundError:
            self.send_error(404, "Archivo estático no encontrado")
            return
            
    def registrar_alumno(self):
        with open("plantilla.html", "r", encoding="utf-8") as f:
            contenido_html = f.read()
        with open("alumnos.html", "r", encoding="utf-8") as f:
            cuerpo = f.read()
        ahora = datetime.datetime.now().strftime("%d-%m-%Y | %H:%M")
        html_final = contenido_html.replace("{{CUERPO}}", cuerpo).replace("{{PIE}}", str(ahora))
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_final.encode('utf-8'))

    def registrar_profesor(self):
        nombre_archivo = "profesores.html"
        if not os.path.exists(nombre_archivo):
            nombre_archivo = "registroProfesor.html"
            
        try:
            with open("plantilla.html", "r", encoding="utf-8") as f:
                contenido_html = f.read()
            with open(nombre_archivo, "r", encoding="utf-8") as f:
                cuerpo = f.read()
            ahora = datetime.datetime.now().strftime("%d-%m-%Y | %H:%M")
            html_final = contenido_html.replace("{{CUERPO}}", cuerpo).replace("{{PIE}}", str(ahora))
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html_final.encode('utf-8'))
        except FileNotFoundError:
            self.send_error(404, "No se encontró el archivo HTML de profesores (verifica que se llame 'profesores.html' o 'registroProfesor.html')")

    def registrar_materia(self):
        try:
            conexion = mysql.connector.connect(
                host="localhost", user="root", password="", database="mi_escuela"
            )
            cursor = conexion.cursor()
            cursor.execute("SELECT id_profesores, Nombre, Apellido FROM profesores")
            profesores = cursor.fetchall()
            cursor.close()
            conexion.close()
            opciones_profesores = ""
            for id_prof, nombre, apellido in profesores:
                opciones_profesores += f'<option value="{id_prof}">{nombre} {apellido}</option>\n'
            with open("plantilla.html", "r", encoding="utf-8") as f:
                contenido_html = f.read()
            with open("materias.html", "r", encoding="utf-8") as f:
                cuerpo = f.read()
            selector_html = f"""
            <select name="id_profesores" required style="padding: 10px; border: 1px solid #cccccc; border-radius: 4px; font-size: 15px; background: white; width: 100%;">
                <option value="" disabled selected>Selecciona un profesor...</option>
                {opciones_profesores}
            </select>
            """
            cuerpo_modificado = cuerpo.replace('<input type="number" name="id_profesores" required>', selector_html)

            ahora = datetime.datetime.now().strftime("%d-%m-%Y | %H:%M")
            html_final = contenido_html.replace("{{CUERPO}}", cuerpo_modificado).replace("{{PIE}}", str(ahora))
            
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html_final.encode('utf-8'))
        except Exception as e:
            self.send_error(500, f"Error al cargar el selector de profesores: {e}")
        
    def guardarAlumno(self):
        try:
            longitud_contenido = int(self.headers['Content-Length'])
            datos_crudos = self.rfile.read(longitud_contenido).decode('utf-8')
            datos_parseados = dict(parse_qsl(datos_crudos))
            
            nombre = datos_parseados.get('nombre', 'Anonimo')
            apellido = datos_parseados.get('apellido', 'Anonimo')
            fecha_nac = datos_parseados.get('nacimiento', '2000-01-01')
            grado = int(datos_parseados.get('grado', 1))  
            seleccion = datos_parseados.get('curso', 'A')
            email = datos_parseados.get('email', 'sin@correo.com')
            
            conexion = mysql.connector.connect(
                host="localhost", user="root", password="", database="mi_escuela"
            )
            cursor = conexion.cursor()
            
            query = """INSERT INTO alumnos (Nombre, Apellido, Fecha_Nacimiento, Grado, Seleccion, Email) 
                       VALUES (%s, %s, %s, %s, %s, %s)"""
            valores = (nombre, apellido, fecha_nac, grado, seleccion, email)
            
            cursor.execute(query, valores)
            conexion.commit()
            cursor.close()
            conexion.close()
            
            self.send_response(303)
            self.send_header('Location', '/alumnos')
            self.end_headers()
        except Exception as e:
            self.send_error(500, f"Error al insertar en phpMyAdmin: {e}")
    
    def guardarProfesor(self):
        try:
            longitud_contenido = int(self.headers['Content-Length'])
            datos_crudos = self.rfile.read(longitud_contenido).decode('utf-8')
            datos_parseados = dict(parse_qsl(datos_crudos))
            
            nombre = datos_parseados.get('nombre', 'Anonimo')
            apellido = datos_parseados.get('apellido', 'Anonimo')
            mail = datos_parseados.get('email', '') or datos_parseados.get('mail', '')
            telefono = datos_parseados.get('telefono', '-') or datos_parseados.get('dni', '-')

            conexion = mysql.connector.connect(
                host="localhost", user="root", password="", database="mi_escuela"
            )
            cursor = conexion.cursor()
            
            query = """INSERT INTO profesores (Nombre, Apellido, Mail, Telefono) 
                       VALUES (%s, %s, %s, %s)"""
            valores = (nombre, apellido, mail, telefono)
            
            cursor.execute(query, valores)
            conexion.commit()
            cursor.close()
            conexion.close()
            
            self.send_response(303)
            self.send_header('Location', '/profesores')
            self.end_headers()
        except Exception as e:
            self.send_error(500, f"Error al guardar profesor en phpMyAdmin: {e}")

    def guardarMateria(self):
        try:
            longitud_contenido = int(self.headers['Content-Length'])
            datos_crudos = self.rfile.read(longitud_contenido).decode('utf-8')
            datos_parseados = dict(parse_qsl(datos_crudos))
            
            nombre = datos_parseados.get('nombre', 'Sin Nombre')
            grado = int(datos_parseados.get('grado', 0))
            
            seccion = datos_parseados.get('seccion', 'A')
            
            id_profesores = int(datos_parseados.get('id_profesores', 0))

            conexion = mysql.connector.connect(
                host="localhost", user="root", password="", database="mi_escuela"
            )
            cursor = conexion.cursor()
            
            query = """INSERT INTO materias (Nombre, Grado, Seccion, id_Profesores) 
                       VALUES (%s, %s, %s, %s)"""
            valores = (nombre, grado, seccion, id_profesores)
            
            cursor.execute(query, valores)
            conexion.commit()
            cursor.close()
            conexion.close()
            
            self.send_response(303)
            self.send_header('Location', '/materias')
            self.end_headers()
        except Exception as e:
            self.send_error(500, f"Error al guardar materia en phpMyAdmin: {e}")
            
    def generar_lista_alumnos(self):
        try:
            conexion = mysql.connector.connect(
                host="localhost", user="root", password="", database="mi_escuela"
            )
            cursor = conexion.cursor()
            cursor.execute("SELECT Apellido, Email FROM alumnos")
            resultados = cursor.fetchall()
            cursor.close()
            conexion.close()
        except Exception as e:
            self.send_error(500, f"Error al leer de la base de datos: {e}")
            return

        with open("plantilla.html", "r", encoding="utf-8") as f:
            contenido_html = f.read()

        lista_dinamica = "<h2>Lista de Alumnos</h2><ul style='line-height: 2; font-size: 16px;'>"
        for apellido, email in resultados:
            lista_dinamica += f"<li>Registro: <strong>{apellido}</strong> — Contacto: <em>{email}</em></li>"
        lista_dinamica += "</ul>"
        
        resumen = "Total de registros en tabla alumnos: " + str(len(resultados))
        html_final = contenido_html.replace("{{CUERPO}}", lista_dinamica).replace("{{PIE}}", resumen)
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_final.encode('utf-8'))

    def generar_lista_profesores(self):
        try:
            conexion = mysql.connector.connect(
                host="localhost", user="root", password="", database="mi_escuela"
            )
            cursor = conexion.cursor()
            cursor.execute("SELECT id_profesores, Nombre, Apellido, Mail FROM profesores")
            resultados = cursor.fetchall()
            cursor.close()
            conexion.close()
        except Exception as e:
            self.send_error(500, f"Error al leer profesores de la base de datos: {e}")
            return

        with open("plantilla.html", "r", encoding="utf-8") as f:
            contenido_html = f.read()

        lista_dinamica = "<h2>Lista de Profesores</h2><ul style='line-height: 2; font-size: 16px;'>"
        for id_prof, nombre, apellido, mail in resultados:
            lista_dinamica += f"<li>[ID: {id_prof}] Profesor: <strong>{nombre} {apellido}</strong> — Contacto: <em>{mail}</em></li>"
        lista_dinamica += "</ul>"
        
        resumen = "Total de registros en tabla profesores: " + str(len(resultados))
        html_final = contenido_html.replace("{{CUERPO}}", lista_dinamica).replace("{{PIE}}", resumen)
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_final.encode('utf-8'))

    def generar_lista_materias(self):
        try:
            conexion = mysql.connector.connect(
                host="localhost", user="root", password="", database="mi_escuela"
            )
            cursor = conexion.cursor()
            
            query = """
                SELECT materias.Nombre, materias.Grado, materias.Seccion, profesores.Nombre, profesores.Apellido 
                FROM materias 
                INNER JOIN profesores ON materias.id_Profesores = profesores.id_profesores
            """
            cursor.execute(query)
            resultados = cursor.fetchall()
            cursor.close()
            conexion.close()
        except Exception as e:
            self.send_error(500, f"Error al leer materias enlazadas de la base de datos: {e}")
            return

        with open("plantilla.html", "r", encoding="utf-8") as f:
            contenido_html = f.read()

        lista_dinamica = "<h2>Lista de Materias</h2><ul style='line-height: 2; font-size: 16px;'>"
        for mat_nom, grado, seccion, prof_nom, prof_ape in resultados:
            lista_dinamica += f"<li>Materia: <strong>{mat_nom}</strong> — Grado: <em>{grado}°</em> — Sección: <em>{seccion}</em> — Docente: <strong>{prof_nom} {prof_ape}</strong></li>"
        lista_dinamica += "</ul>"
        
        resumen = "Total de registros en tabla materias: " + str(len(resultados))
        html_final = contenido_html.replace("{{CUERPO}}", lista_dinamica).replace("{{PIE}}", resumen)
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_final.encode('utf-8'))
        
servidor = HTTPServer(('localhost', 8000), Manejador)
print("Servidor activo en http://localhost:8000")
servidor.serve_forever()