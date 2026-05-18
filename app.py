from flask import Flask, render_template, request, redirect, session, flash
#import mysql.connector
import pyodbc
app = Flask(__name__)
app.secret_key = "proyectoeco_secret"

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

    correo = request.form["correo"]
    password = request.form["password"]

    sql = """
    SELECT id, nombre, correo, [password], rol
    FROM usuarios
    WHERE correo = ? AND [password] = ?
    """

    cur = db.cursor()
    cur.execute(sql, (correo, password))

    usuario = cur.fetchone()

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
    nombre = request.form["nombre"]
    correo = request.form["correo"]
    contra = request.form["password"]
    rol = request.form["rol"]

    sql = """
    INSERT INTO usuarios(id, nombre, correo, [password], rol)
    VALUES(COALESCE((SELECT MAX(id) FROM usuarios), 0)+1, ?,?,?,?)
    """

    valores = (nombre, correo, contra, rol)
    cur = db.cursor()
    cur.execute(sql, valores)
    db.commit()

    return redirect("/")

#Crear publicaciones 
@app.route("/publicar")
def publicar():
    return render_template("tienda.html")

#Creacion de publicaciones 
@app.route("/guardar_publicacion", methods = ["POST"])
def guardar_publicacion(): 
    restaurante = request.form["restaurante"]
    residuo = request.form["residuo"]
    cantidad = request.form["cantidad"]
    ubicacion = request.form["ubicacion"]
    precio = request.form["precio"]

    sql = """
    INSERT INTO publicaciones 
    (id, restaurante, residuo, cantidad, ubicacion, precio)

    VALUES(COALESCE((SELECT MAX(id) FROM publicaciones), 0)+1, ?,?,?,?,?)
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

#Eliminar publicacion
@app.route("/eliminar_publicacion/<int:id>", methods=["POST"])
def eliminar_publicacion(id):
    cur = db.cursor()
    cur.execute("DELETE FROM publicaciones WHERE id = ?", (id,))
    db.commit()
    return redirect("/publicaciones")

#Cerrar sesion
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

#Marketplace para granjas
@app.route("/marketplace")
def marketplace():
    cursor.execute("SELECT * FROM publicaciones")
    publicaciones = cursor.fetchall()
    return render_template("granjasTienda.html", publicaciones=publicaciones)

#Agregar al carrito
@app.route("/agregar_carrito/<int:id>", methods=["POST"])
def agregar_carrito(id):
    if "carrito" not in session:
        session["carrito"] = []
    carrito = session["carrito"]
    carrito.append(id)
    session["carrito"] = carrito
    flash("Producto agregado al carrito.", "success")
    return redirect("/marketplace")

#Ver carrito
@app.route("/carrito")
def carrito():
    ids = session.get("carrito", [])
    items = []
    if ids:
        cur = db.cursor()
        for pub_id in ids:
            cur.execute("SELECT * FROM publicaciones WHERE id = ?", (pub_id,))
            pub = cur.fetchone()
            if pub:
                items.append(pub)
    total = sum(float(item[5]) for item in items)
    return render_template("carrito.html", items=items, total=total)

#Pagar
@app.route("/pagar", methods=["POST"])
def pagar():
    session.pop("carrito", None)
    flash("Pago realizado con exito. Gracias por tu compra.", "success")
    return redirect("/carrito")

#Compras (legacy redirect)
@app.route("/compras")
def compras():
    return redirect("/carrito")

#Perfil
@app.route("/perfil")
def perfil():
    return render_template("perfil.html")

@app.route("/")
def inicio(): 
    return render_template("index.html") 

if __name__ == '__main__':
    app.run(debug=True)