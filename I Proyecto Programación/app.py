import os #Importamos OS para poder encontrar el archivo excel (si existew)
import re #Importamos  re(Regular Expressions) para validar el correo
from functools import wraps #Importamos wraps
import openpyxl #Imporamos openpyxl para trabajar con Excel
from flask import Flask, flash, redirect, render_template, request, session, url_for #Importamos todo lo necesario para usar Flask
#Flask: Con esto creamos la aplicación
#flash: Mostramos mensajes temporales
#redirect: Rediccionamos a otra página
#render_template: Carga un HTML
#request: podemos leer información de un formulario
#session: Hacemos una sesión
#url_for:



app = Flask(__name__) #Se crea la app
app.secret_key = "gestor-contactos-secret" #Se crea una llave secreta para proteger información como la sesión 

EXCEL_FOLDER = os.path.dirname(os.path.abspath(__file__)) #Encuentra el FOLDER donde se encuentra el archivo app.py (el mismo donde está el excel)
EXCEL_FILE = os.path.join(EXCEL_FOLDER, "contactos.xlsx") #Crea una ruta con la dirección del archivo de excel

#Lista con los encabezados para el excel
HEADERS = [
    "Nombre",
    "Apellido",
    "Teléfono",
    "Correo",
    "direccion",
    "Categoría",
    "Favorito",
]

#Lista con las categorias que puede tener un contacto
CATEGORIES = ["Familia", "Trabajo", "Amigos", "Otro"]

#Diccionario con la información que tendrá el usuario por defecto
DEFAULT_PROFILE = {
    "nombre": "Hanzel Traña",
    "direccion": "COTEPECOS",
    "telefono": "+506 70683221",
    "correo": "hanzel@cotepecos.com",
}

#Función para inicializar el excel
def init_excel():
    if not os.path.exists(EXCEL_FILE): #Comprueba si existe un archivo excel
        #Si no existe un archivo excel, hace lo siguiente:
        #Crea el archivo con los encabezados y lo guarda en la ruta que creamos antes
        wb = openpyxl.Workbook() 
        ws = wb.active
        ws.title = "Contactos"
        ws.append(HEADERS)
        wb.save(EXCEL_FILE)
        return

    wb = openpyxl.load_workbook(EXCEL_FILE) #Abre el archivo excel
    ws = wb.active
    current_headers = [ws.cell(row=1, column=i).value for i in range(1, len(HEADERS) + 1)] #Recorre la primera fila donde están los encabezados

    #Corrige los encabezadaos en caso de que estén incorrecots
    if current_headers != HEADERS and ws.max_row <= 1:
        for index, header in enumerate(HEADERS, start=1):
            ws.cell(row=1, column=index).value = header
        wb.save(EXCEL_FILE)

#Fución para asegurar que el usuario haya iniciado sesión antes de entrar a una página para protegerla
def login_required(view): #view es la función (página) que se quiere proteger 
    @wraps(view) #Mantiene la información original de view
    def wrapped_view(*args, **kwargs): #Reemplaza la función original
        if not session.get("logged_in"): #Comprueba si hay una sesiónn
            return redirect(url_for("login")) #Si no hay sesión, redirije al login
        return view(*args, **kwargs)

    return wrapped_view

#Verifica si existe un perfil en la sesión
def ensure_profile():
    if "profile" not in session: #Valida si hay perfil en la sesión
        session["profile"] = DEFAULT_PROFILE.copy() #Si no hay, crea un perfil usando los datos por defectos
    return session["profile"] #Devuelve el perfil

#Función para verificar si el contacto es favorito
def normalize_favorite(value):
    return str(value or "").strip().lower() in {"si", "sí", "true", "1", "on", "favorito"}

#Función para convertir el excel en un diccionario
def contact_from_row(row_number, row_values): #row_number: fila #row_values: valores de esa fila
    values = list(row_values) + [""] * (len(HEADERS) - len(row_values)) #completa las columnas faltantes con ""
    favorite = normalize_favorite(values[6]) #Asigna a favorite True o false dependiendo si es o no es favorito
    first_name = str(values[0] or "").strip() #Obtiene el nombre
    last_name = str(values[1] or "").strip() #Obiene el apellido
    full_name = f"{first_name} {last_name}".strip() #Junta el nombre y apellido para tener el nombre completo

    #Devuelve un diccionario con toda la información
    return {
        "row_id": row_number,
        "nombre": first_name,
        "apellido": last_name,
        "telefono": str(values[2] or "").strip(),
        "correo": str(values[3] or "").strip(),
        "direccion": str(values[4] or "").strip(),
        "categoria": str(values[5] or "Otro").strip(),
        "favorito": favorite,
        "favorito_excel": "Si" if favorite else "No",
        "tipo": "Favorito" if favorite else "Normal",
        "estado": "Conectado" if favorite else "Desconectado",
        "nombre_completo": full_name or first_name,
    }   


#Función para obtener todos los contactos de excel
def get_all_contacts():
    #Abre el excel
    wb = openpyxl.load_workbook(EXCEL_FILE)
    ws = wb.active
    #Lista para guardar los contactos
    contacts = []
    
    #For para recorrer las filas para sacar los datos
    for row_number, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if any(cell is not None and str(cell).strip() for cell in row): #Verifica que la fila no esté vacía
            contacts.append(contact_from_row(row_number, row)) #agrega el contacto a la lista usando la función contact_from_row

    return contacts 


#Función para buscar un contacto
def get_contact(row_id):
    wb = openpyxl.load_workbook(EXCEL_FILE)
    ws = wb.active

    #Si la fila es menor a 2 o mayor al número máximo de filas devuelve none, evita que busque los encabezados, filas negativas o filas más allá de los contactos
    if row_id < 2 or row_id > ws.max_row:
        return None

    #Recorre cada fila y obtiene el valor    
    row = [ws.cell(row=row_id, column=column).value for column in range(1, len(HEADERS) + 1)]
    #Si hay una celda vacía devuelve none
    if not any(row):
        return None

    #Devuelve el contacto
    return contact_from_row(row_id, row)

#Función para guardar un contacto nuevo
def write_contact(data, row_id=None):
    #Carga el excel
    wb = openpyxl.load_workbook(EXCEL_FILE)
    ws = wb.active
    #Crea una lista con todos los datos para agregar el contacto
    values = [
        data["nombre"].strip(),
        data.get("apellido", "").strip(),
        data["telefono"].strip(),
        data["correo"].strip(),
        data.get("direccion", "").strip(),
        data.get("categoria", "Otro").strip(),
        "Si" if data.get("favorito") else "No",
    ]

    #Si la fila no existe crea una fila nueva para los datos
    if row_id is None:
        ws.append(values)
    #Si ya existe esa fila, edita los datos  
    else:
        for column, value in enumerate(values, start=1):
            ws.cell(row=row_id, column=column).value = value

    #Guarda el excel
    wb.save(EXCEL_FILE)

#Función para eliminar contactos
def delete_contact(row_id): 
    #Carga el excel
    wb = openpyxl.load_workbook(EXCEL_FILE)
    ws = wb.active
    #Verifica si la fila es válida
    if 2 <= row_id <= ws.max_row:
        ws.delete_rows(row_id, 1) #Si es válida, elimina la celda
        wb.save(EXCEL_FILE) #Guarda el excel
        return True

    return False #Si la fila no existe devuelve false

#Obtiene los datos del formulario para agregar contactos
def get_form_data():
    return {
        "nombre": request.form.get("nombre", "").strip(),
        "apellido": request.form.get("apellido", "").strip(),
        "telefono": request.form.get("telefono", "").strip(),
        "correo": request.form.get("correo", "").strip(),
        "direccion": request.form.get("direccion", "").strip(),
        "categoria": request.form.get("categoria", "Otro").strip(),
        "favorito": request.form.get("favorito") == "Si", #Convierte el resultado en un booleano
    }

#Valida los datos
def validate_contact(data):
    #Lista para almacenar los errores
    errors = []

    #Campos obligatorios    
    required_fields = {
        "nombre": "nombre",
        "apellido": "apellido",
        "telefono": "telefono",
        "correo": "correo",
        "direccion": "direccion",
        "categoria": "categoria",
    }

    #Busca campos vacíos
    missing = [label for field, label in required_fields.items() if not data.get(field)]
    #Si hay campos vacíos guarda el error
    if missing:
        errors.append("Todos los campos son obligatorios.")

    #Verifica que el telefono sean números y tenga 8 digitos
    if data["telefono"] and (not data["telefono"].isdigit() or len(data["telefono"]) != 8):
        errors.append("El numero de telefono debe tener exactamente 8 digitos.")

    
    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"#Formato que tiene que llevar el email
    #Si el correo no tiene el formato, guarda el error
    if data["correo"] and not re.match(email_pattern, data["correo"]):
        errors.append("El correo electronico debe tener un formato valido.")

    #Verifica que la categoria esté dentro de las categorias disponibles
    if data["categoria"] not in CATEGORIES:
        errors.append("Seleccione una categoria valida.")

    return errors


#Función para buscar contactos
def search_by_name(query):
    query = query.strip().lower() #Quita espacios y pone el texto en minuscula
    #Verifica que el texto no esté vacío
    if not query:
        return []

    
    return [
        contact
        #Busca entre todos los contactos 
        for contact in get_all_contacts()
        if query in contact["nombre"].lower()
        or query in contact["apellido"].lower()
        or query in contact["nombre_completo"].lower()
    ]

#Define la ruta principal
@app.route("/", methods=["GET", "POST"])
def login(): #Función para el login
    if request.method == "POST":
        username = request.form.get("usuario", "").strip()
        password = request.form.get("password", "").strip()

        #Comprueba que el usuario y la contraseña sean las correctas
        if username == "admin" and password == "1234":
            session["logged_in"] = True #Establece la sesión
            session["username"] = username
            ensure_profile()
            return redirect(url_for("inicio"))#redirije al inicio

        flash("Usuario o contrasena incorrectos.", "error") 

    return render_template("index.html")



@app.route("/logout", methods=["POST", "GET"])
def logout():
    session.clear() #Borra todos los datos almacenados en la sesión
    flash("Se ha cerrado la sesion. Gracias por usar el sistema.", "success")#Muestra un mensaje temporal
    return redirect(url_for("login")) #Redirije al login


#Muestra la información del perfil
@app.route("/perfil")
@login_required
def perfil():
    return render_template("perfil.html", profile=ensure_profile())#Carga el perfil y lo envía al HTML


#Permite editar la información del perfil
@app.route("/perfil/editar", methods=["GET", "POST"])
@login_required
def editar_perfil():
    profile = ensure_profile() #Obtiene el perfil actual

    if request.method == "POST":
        #Crea un diccionario con los datos actualizados
        updated_profile = {
            "nombre": request.form.get("nombre", "").strip(),
            "trabajo": request.form.get("trabajo", "").strip(),
            "telefono": profile.get("telefono", DEFAULT_PROFILE["telefono"]),
            "correo": profile.get("correo", DEFAULT_PROFILE["correo"]),
        }
        #Verifica que nombre y direccion no estén vacíos
        if not updated_profile["nombre"] or not updated_profile["trabajo"]:
            flash("Nombre y trabajo son obligatorios.", "error")
            return render_template("editar_perfil.html", profile=updated_profile)

        session["profile"] = updated_profile #Guarda el perfil actualizado en la sesión
        flash("Se han guardado los cambios con exito.", "success")
        returnz| redirect(url_for("perfil"))

    return render_template("editar_perfil.html", profile=profile)

#Página principal
@app.route("/inicio")
@login_required
def inicio():
    contacts = get_all_contacts()#Página principal
    ordered = request.args.get("orden") == "nombre"#Verifica si se deben ordenar

    #Ordena los contactos alfabéticamente por nombre completo
    if ordered:
        contacts = sorted(contacts, key=lambda contact: contact["nombre_completo"].lower())

    return render_template("principal.html", contacts=contacts, ordered=ordered)

#Página para agregar contactos
@app.route("/agregar", methods=["GET", "POST"])
@login_required 
def agregar():

    #Contacto vacío para mostrar el formulario por primera vez
    contact = {
        "nombre": "",
        "apellido": "",
        "telefono": "",
        "correo": "",
        "direccion": "",
        "categoria": "Familia",
        "favorito": False,
    }

    if request.method == "POST":
        contact = get_form_data()  #Obtiene los datos del formulario
        errors = validate_contact(contact) #Valida los datos

        #Si hay errores los muestra
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("agregar.html", contact=contact, categories=CATEGORIES)

        write_contact(contact) #Guarda el contacto
        flash("Contacto agregado con exito.", "success")
        return redirect(url_for("inicio"))

    return render_template("agregar.html", contact=contact, categories=CATEGORIES)

#Página para buscar contactos
@app.route("/buscar")
@login_required
def buscar():
    query = request.args.get("q", "").strip() #Obtiene el texto de búsqueda
    contacts = search_by_name(query) if query else [] #Busca coincidencias

    return render_template("buscar.html", contacts=contacts, query=query)


#Página para buscar contactos antes de editarlos
@app.route("/editar")
@login_required
def buscar_para_editar():
    query = request.args.get("q", "").strip()
    contacts = search_by_name(query) if query else []

    return render_template("buscar_editar.html", contacts=contacts, query=query)

#Página para editar un contacto específico
@app.route("/editar/<int:row_id>", methods=["GET", "POST"])
@login_required
def editar(row_id):

    contact = get_contact(row_id) #Obtiene el contacto usando el número de fila

    #Si no existe el contacto devuelve un error
    if not contact:
        flash("No se encontro el contacto solicitado.", "error")
        return redirect(url_for("inicio"))

    if request.method == "POST":
        updated_contact = get_form_data() #Obtiene los datos editados
        errors = validate_contact(updated_contact) #Valida los datos

        #Si hay errores los muestra
        if errors:
            for error in errors:
                flash(error, "error")
            updated_contact["row_id"] = row_id
            return render_template(
                "editar.html",
                contact=updated_contact,
                categories=CATEGORIES,
            )

        write_contact(updated_contact, row_id=row_id)#Actualiza el contacto

        flash("Contacto actualizado con exito.", "success")

        return redirect(url_for("contacto", row_id=row_id))

    return render_template("editar.html", contact=contact, categories=CATEGORIES)


#Elimina un contacto
@app.route("/eliminar/<int:row_id>", methods=["POST"])
@login_required
def eliminar(row_id):

    #Verifica si el contacto pudo eliminarse
    if delete_contact(row_id):
        flash("Contacto eliminado con exito.", "success")
    else:
        flash("No se pudo eliminar el contacto.", "error")

    return redirect(url_for("inicio"))


#Muestra los detalles de un contacto
@app.route("/contacto/<int:row_id>")
@login_required
def contacto(row_id):

    contact = get_contact(row_id) #Obtiene el contacto

    #Si el contacto no existe
    if not contact:
        flash("No se encontro el contacto solicitado.", "error")
        return redirect(url_for("inicio"))

    return render_template("detalles.html", contact=contact)


#Página de reportes
@app.route("/reporte")
@login_required
def reporte():

    contacts = get_all_contacts() #Obtiene todos los contactos

    #Cuenta cuántos contactos son favoritos
    favorite_count = sum(1 for contact in contacts if contact["favorito"])

    return render_template(
        "reporte.html",
        total_contacts=len(contacts), #Cantidad total de contactos
        favorite_count=favorite_count, #Cantidad de favoritos
    )

#Inicializa el excel al arrancar la aplicación
init_excel()


#Verifica si el archivo fue ejecutado directamente
if __name__ == "__main__":
    app.run(debug=True) #Inicia el servidor Flask en modo debug
