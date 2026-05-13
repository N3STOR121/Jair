from flask import Flask, render_template, Request, redirect
#import mysql.connector
import pyodbc
app = Flask(__name__)

#Conexion a la base de datos 
db = pyodbc.connect(
    r"DRIVER={SQL Server};"
    r"SERVER=5J9B6J3-L4\SQLEXPRESS;"
    r"DATABASE=MarcketPlace;"
    r"Trusted_Connection=yes;"
)

cursor = db.cursor()
#Inicio de la pagina web 
@app.route('/index')
def index():
    return render_template('index.html')

@app.route("/login", methods=["POST"])
def iniciar_sesion():

    correo = Request.form["correo"]
    password = Request.form["password"]

    sql = """
    SELECT * FROM usuarios
    WHERE correo = ?
    AND password = ?
    """

    cursor.execute(sql, (correo, password))

    usuario = cursor.fetchone()

    if usuario:

        rol = usuario[4]

        # RESTAURANTE
        if rol == "restaurante":

            return redirect("/publicar")

        # GRANJA
        elif rol == "granja":

            return redirect("/marketplace")

    else:

        return "Correo o contraseña incorrectos"




#Registro 
@app.route("/registro")
def registro():
    return render_template("RegistroRestaurantes.html")

#Guardar usuario
@app.route("/guardar_usuario", methods=["POST"])
def guardar_usuario():
    nombre = Request.form["nombre"]
    correo = Request.form["correo"]
    contra = Request.form["password"]
    rol = Request.form["rol"]

    sql = """
    INSERT INTO usuarios(nombre, correo, password, rol)
    VALUES(%s,%s,%s,%s)
    """

    valores = (nombre,correo,contra,rol)
    cursor.execute(sql,valores)
    db.commit()

    return redirect("/")

#Crear publicaciones 
@app.route("/publicar")
def publicar():
    return render_template("tienda.html")

#Creacion de publicaciones 
@app.route("/guardar_publicacion", methods = ["POST"])
def guardar_publicacion(): 
    restaurante = Request.form["restaurante"],
    residuo = Request.form["residuo"],
    cantidad = Request.form["cantidad"],
    ubicacion = Request.form["ubicacion"],
    precio = Request.form["precio"]

    sql = """
    INSERT INTO publicaciones 
    (restaurante,residuo,cantidad,ubicacion,precio)

    VALUES(%s,%s,%s,%s,%s)
    """
    valores = (
        restaurante,
        residuo,
        cantidad,
        ubicacion, 
        precio,
    )

    cursor.execute(sql, valores)
    db.commit()

    return redirect("/publicaciones")

#Ver publicaciones 
@app.route("/publicaciones")
def publicaciones(): 
    cursor.execute("SELECT * FROM publicaciones")
    publicaciones = cursor.fetchall()

    return render_template(
        "verPublicaciones.html",
        publicaciones = publicaciones
    )
@app.route("/")
def inicio(): 
    return render_template("index.html") 

if __name__ == '__main__':
    app.run(debug=True)