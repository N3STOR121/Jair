from flask import Flask, render_template, request, redirect, session, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.secret_key = "proyectoeco_secret"
#Configuración inicial de la base de datos bro, no se te olviden estas lineas#
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///marketplace.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Inicialización: 
db = SQLAlchemy(app)

# ===================
# Modelos
# ===================

class Usuario(db.Model):
    __tablename__= "usuarios"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100))
    correo = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    rol = db.Column(db.String(100))

class Publicaciones(db.Model):
    __tablename__= "publicaciones"
    id = db.Column(db.Integer, primary_key=True)
    restaurante = db.Column(db.String(100))
    residuo = db.Column(db.String(100))
    cantidad = db.Column(db.String(50))
    ubicacion = db.Column(db.String(100))
    precio = db.Column(db.String(50))
    
with app.app_context():
    db.create_all()

#Inicio de la pagina web (Rutas)

@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')
 #login
@app.route("/login", methods=["POST"])
def iniciar_sesion():

    correo = request.form["correo"]
    password = request.form["password"]
    
    usuario = Usuario.query.filter_by(
        correo=correo,
        password=password
        ).first()
    
    if usuario:
        
        session["usuario_id"] = usuario.id
        session["rol"] = usuario.rol
        
        if usuario.rol == "restaurante":
            return redirect("/publicar")
        
        elif usuario.rol == "granja":
            return redirect("/marketplace")
        
    return render_template("index.html", error="Correo o contraseña incorrectos") 
        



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

    existe = Usuario.query.filter_by(correo=correo).first()
    
    if existe:
        return "El correo ya ha sido registrado"
    
    nuevo_usuario = Usuario(
        nombre=nombre,
        correo=correo,
        password=contra,
        rol=rol
    )
    
    db.session.add(nuevo_usuario)
    
    db.session.commit()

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
    
    nueva_publicacion = Publicaciones(
        restaurante=restaurante,
        residuo=residuo,
        cantidad=cantidad,
        ubicacion=ubicacion, 
        precio=precio,
    )

    db.session.add(nueva_publicacion)
    db.session.commit()

    return redirect("/publicaciones")

#Ver publicaciones 
@app.route("/publicaciones")
def publicaciones(): 
    publicaciones = Publicaciones.query.all()

    return render_template(
        "verPublicaciones.html",
        publicaciones = publicaciones
    )

#Eliminar publicacion
@app.route("/eliminar_publicacion/<int:id>", methods=["POST"])
def eliminar_publicacion(id):
    publicacion = Publicaciones.query.get(id)
    if publicacion:
        db.session.delete(publicacion)
        db.session.commit()
    return redirect("/publicaciones")

#Marketplace para granjas
@app.route("/marketplace")
def marketplace():
    publicaciones = Publicaciones.query.all()
    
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
    for pub_id in ids:
        
        publicaciones = Publicaciones.query.get(pub_id)
        
        if publicaciones:
            items.append(publicaciones)
            
    total = sum(float(item.precio) for item in items)
    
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

#Cerrar sesion
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == '__main__':
    app.run(debug=True)