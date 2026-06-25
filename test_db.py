import mysql.connector
conexion = mysql.connector.connect(
    host="localhost",
    user="root",
    password="", 
    database="mi_escuela"
)

print("Conexión exitosa a la base de datos")
    
cursor = conexion.cursor()
cursor.execute("SELECT * FROM ALUMNOS")
resultados = cursor.fetchall()

print("Lista de alumnos:")
for ID_ALUMNO, NOMBRE, APELLIDO in resultados:
    print("ID: ",ID_ALUMNO," - ", NOMBRE, " ",APELLIDO)
    
cursor.close()
conexion.close()
print("Conexión cerrada")