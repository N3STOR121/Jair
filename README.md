# ProyectoEco — Documentación Técnica

## Tabla de Contenidos

1. [Descripción General](#1-descripción-general)
2. [Tecnologías Utilizadas](#2-tecnologías-utilizadas)
3. [Estructura del Proyecto](#3-estructura-del-proyecto)
4. [Base de Datos](#4-base-de-datos)
5. [Rutas y Endpoints](#5-rutas-y-endpoints)
6. [Flujo de Usuario](#6-flujo-de-usuario)
7. [Plantillas HTML](#7-plantillas-html)
8. [Sesiones y Autenticación](#8-sesiones-y-autenticación)
9. [Instalación y Ejecución](#9-instalación-y-ejecución)
10. [Mejoras Futuras](#10-mejoras-futuras)

---

## 1. Descripción General

**ProyectoEco** es un marketplace web que conecta restaurantes con granjas, facilitando la compra y venta de residuos orgánicos o insumos alimenticios. Los restaurantes publican sus residuos disponibles y las granjas pueden explorarlos, agregarlos al carrito y realizar compras.

El sistema maneja dos tipos de usuarios con vistas y permisos distintos:

| Rol         | Acceso principal                          |
|-------------|------------------------------------------|
| `restaurante` | Publicar, ver y eliminar sus publicaciones |
| `granja`      | Explorar el marketplace y comprar        |

---

## 2. Tecnologías Utilizadas

| Componente  | Tecnología                     |
|-------------|-------------------------------|
| Backend     | Python 3 — Flask               |
| ORM         | Flask-SQLAlchemy               |
| Base de datos | SQLite (`marketplace.db`)    |
| Frontend    | HTML5 + CSS3 + Jinja2          |
| Sesiones    | Flask Sessions (cookie-based)  |
| Mensajes flash | Flask flash messages        |

---

## 3. Estructura del Proyecto

```
proyecto/
│
├── app.py                     # Aplicación principal (rutas, modelos, configuración)
├── marketplace.db             # Base de datos SQLite (generada automáticamente)
│
├── templates/
│   ├── index.html             # Login / página de inicio
│   ├── RegistroRestaurantes.html  # Formulario de registro
│   ├── tienda.html            # Formulario para crear publicaciones (rol: restaurante)
│   ├── verPublicaciones.html  # Lista de publicaciones propias
│   ├── granjasTienda.html     # Marketplace para granjas
│   ├── carrito.html           # Vista del carrito de compras
│   └── perfil.html            # Página de perfil de usuario
│
└── static/
    └── CSS/
        ├── style.css          # Estilos globales (login, registro)
        └── granjaTinda.css    # Estilos del marketplace de granjas
```

---

## 4. Base de Datos

La base de datos se crea automáticamente al iniciar la aplicación mediante `db.create_all()`.

### Tabla: `usuarios`

Almacena las cuentas de todos los usuarios registrados.

| Columna   | Tipo         | Descripción                          |
|-----------|--------------|--------------------------------------|
| `id`      | Integer (PK) | Identificador único                  |
| `nombre`  | String(100)  | Nombre del usuario o empresa         |
| `correo`  | String(100)  | Correo electrónico (único)           |
| `password`| String(100)  | Contraseña en texto plano*           |
| `rol`     | String(100)  | `"restaurante"` o `"granja"`         |

> ⚠️ **Nota de seguridad:** Las contraseñas se guardan en texto plano. Para producción se recomienda usar `werkzeug.security` con `generate_password_hash` y `check_password_hash`.

### Tabla: `publicaciones`

Almacena los residuos publicados por los restaurantes.

| Columna      | Tipo         | Descripción                         |
|--------------|--------------|-------------------------------------|
| `id`         | Integer (PK) | Identificador único                 |
| `restaurante`| String(100)  | Nombre del restaurante              |
| `residuo`    | String(100)  | Tipo de residuo u orgánico          |
| `cantidad`   | String(50)   | Cantidad disponible                 |
| `ubicacion`  | String(100)  | Ubicación del restaurante           |
| `precio`     | String(50)   | Precio del producto                 |

---

## 5. Rutas y Endpoints

### Rutas públicas (sin sesión requerida)

| Método | Ruta              | Función            | Descripción                              |
|--------|-------------------|--------------------|------------------------------------------|
| GET    | `/` o `/index`    | `index()`          | Muestra la página de login               |
| POST   | `/login`          | `iniciar_sesion()` | Procesa el formulario de inicio de sesión|
| GET    | `/registro`       | `registro()`       | Muestra el formulario de registro        |
| POST   | `/guardar_usuario`| `guardar_usuario()`| Registra un nuevo usuario en la BD       |

### Rutas para restaurantes

| Método | Ruta                          | Función                 | Descripción                        |
|--------|-------------------------------|-------------------------|------------------------------------|
| GET    | `/publicar`                   | `publicar()`            | Formulario para nueva publicación  |
| POST   | `/guardar_publicacion`        | `guardar_publicacion()` | Guarda la publicación en la BD     |
| GET    | `/publicaciones`              | `publicaciones()`       | Lista todas las publicaciones      |
| POST   | `/eliminar_publicacion/<id>`  | `eliminar_publicacion()`| Elimina una publicación por ID     |

### Rutas para granjas

| Método | Ruta                        | Función            | Descripción                          |
|--------|-----------------------------|--------------------|--------------------------------------|
| GET    | `/marketplace`              | `marketplace()`    | Vista del marketplace con publicaciones |
| POST   | `/agregar_carrito/<id>`     | `agregar_carrito()`| Agrega un producto al carrito (sesión) |
| GET    | `/carrito`                  | `carrito()`        | Muestra el carrito con total         |
| POST   | `/pagar`                    | `pagar()`          | Vacía el carrito y confirma la compra|

### Rutas generales

| Método | Ruta       | Función      | Descripción                        |
|--------|------------|--------------|------------------------------------|
| GET    | `/perfil`  | `perfil()`   | Página de perfil del usuario       |
| GET    | `/logout`  | `logout()`   | Cierra sesión y limpia la cookie   |
| GET    | `/compras` | `compras()`  | Redirección legacy a `/carrito`    |

---

## 6. Flujo de Usuario

### Flujo: Restaurante

```
Registro → Login → /publicar (crear publicación)
                 → /publicaciones (ver y eliminar publicaciones)
                 → /logout
```

### Flujo: Granja

```
Registro → Login → /marketplace (explorar publicaciones)
                 → /agregar_carrito/<id> (agregar al carrito)
                 → /carrito (ver carrito y total)
                 → /pagar (confirmar compra)
                 → /logout
```

### Lógica de login (`iniciar_sesion`)

1. Recibe `correo` y `password` del formulario.
2. Busca el usuario en la BD con ambos campos.
3. Si existe, guarda `usuario_id` y `rol` en la sesión.
4. Redirige según el rol:
   - `restaurante` → `/publicar`
   - `granja` → `/marketplace`
5. Si no existe, regresa a `index.html` con mensaje de error.

---

## 7. Plantillas HTML

### `index.html` — Inicio de sesión

Contiene un formulario con dos campos: `correo` y `password`, que hace POST a `/login`. Muestra un mensaje de error en rojo si las credenciales son incorrectas, mediante la variable Jinja2 `{{ error }}`.

### `RegistroRestaurantes.html` — Registro

Formulario para crear una cuenta nueva. Envía los campos `nombre`, `correo`, `password` y `rol` a `/guardar_usuario`. Evita duplicados verificando el correo en la BD antes de insertar.

### `tienda.html` — Crear publicación (Restaurante)

Formulario para publicar un residuo disponible. Campos: `restaurante`, `residuo`, `cantidad`, `ubicacion`, `precio`. Envía a `/guardar_publicacion`.

### `verPublicaciones.html` — Ver publicaciones (Restaurante)

Muestra todas las publicaciones en la BD. Incluye un botón de eliminar por publicación que hace POST a `/eliminar_publicacion/<id>`.

### `granjasTienda.html` — Marketplace (Granja)

Vista principal para las granjas. Muestra todas las publicaciones como tarjetas (`cards`). Cada tarjeta incluye:
- Tipo de residuo, restaurante, cantidad, ubicación y precio.
- Botón "Agregar al carrito" que hace POST a `/agregar_carrito/<id>`.
- Mensajes flash para confirmar acciones.

Los atributos `data-restaurante`, `data-residuo` y `data-ubicacion` están preparados para filtros de búsqueda por JavaScript del lado del cliente.

### `carrito.html` — Carrito de compras

Lista los productos guardados en la sesión con sus precios. Muestra el total calculado con `sum(float(item.precio))`. Incluye botón de pago que hace POST a `/pagar`.

---

## 8. Sesiones y Autenticación

Flask utiliza cookies firmadas para manejar la sesión. Los datos almacenados en `session` son:

| Clave          | Valor                              | Cuándo se guarda       |
|----------------|------------------------------------|------------------------|
| `usuario_id`   | ID del usuario autenticado         | Al hacer login exitoso |
| `rol`          | `"restaurante"` o `"granja"`       | Al hacer login exitoso |
| `carrito`      | Lista de IDs de publicaciones      | Al agregar al carrito  |

La sesión se limpia completamente con `session.clear()` al hacer logout. El carrito se vacía con `session.pop("carrito", None)` al pagar.

> ⚠️ La clave secreta está definida directamente en `app.py` como `"proyectoeco_secret"`. En producción debe moverse a una variable de entorno.

---

## 9. Instalación y Ejecución

### Requisitos

- Python 3.8+
- pip

### Pasos

```bash
# 1. Clonar o descargar el proyecto
cd proyecto/

# 2. Crear entorno virtual (recomendado)
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 3. Instalar dependencias
pip install flask flask-sqlalchemy

# 4. Ejecutar la aplicación
python app.py
```

La base de datos `marketplace.db` se creará automáticamente en la primera ejecución dentro de la carpeta `instance/`.

Abre el navegador en: **http://127.0.0.1:5000**

---

## 10. Mejoras Futuras

| Área              | Mejora sugerida                                                |
|-------------------|----------------------------------------------------------------|
| Seguridad         | Hashear contraseñas con `werkzeug.security`                   |
| Seguridad         | Mover `secret_key` a variable de entorno (`.env`)             |
| Autenticación     | Agregar decorador `@login_required` para proteger rutas        |
| Base de datos     | Agregar relación `usuario_id` en `Publicaciones` para filtrar por dueño |
| Carrito           | Soporte para cantidades por producto                           |
| Frontend          | Activar los filtros de búsqueda en `granjasTienda.html` con JavaScript |
| Pagos             | Integrar pasarela de pago real (Stripe, MercadoPago)           |
| Despliegue        | Usar PostgreSQL y Gunicorn para producción                     |