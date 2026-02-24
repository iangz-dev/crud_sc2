from flask import Flask, render_template, request, redirect, url_for, jsonify
from controller.controllerPlanta import *
from dotenv import load_dotenv
import os
from werkzeug.utils import secure_filename 
from conexionBD import connectionBD
load_dotenv()

def init_db():
    conn = connectionBD()
    if conn is None:
        print("No se pudo conectar para inicializar la BD")
        return
    
    cursor = conn.cursor()

    cursor.execute("""
                    CREATE TABLE IF NOT EXISTS plantas (
                        id INT NOT NULL AUTO_INCREMENT,
                        nombre VARCHAR(45) NOT NULL,
                        ncientifico VARCHAR(45) NOT NULL,
                        tipo VARCHAR(45) NOT NULL,
                        luz VARCHAR(45) NOT NULL,
                        frec_riego VARCHAR(45) NOT NULL,
                        stock VARCHAR(45) NOT NULL,
                        foto VARCHAR(45) NOT NULL,
                        PRIMARY KEY (id)
                    ) ENGINE=InnoDB
                    DEFAULT CHARSET=utf8mb4
                    COLLATE=utf8mb4_0900_ai_ci;
                """)
    conn.commit()
    cursor.close()
    conn.close()

    print("Tabla verificada / creada correctamente")

#Declarando nombre de la aplicación e inicializando, crear la aplicación Flask
app = Flask(__name__)
application = app

msg  =''
tipo =''

#HOME decorador - renderiza vista de grilla con lista de todas las plantas existentes
@app.route('/', methods=['GET','POST'])
def inicio():
    return render_template('public/layout.html', miData = listaPlantas())

#RUTAS
@app.route('/registrar-planta', methods=['GET','POST'])
def addPlanta():
    return render_template('public/acciones/add.html')

#Registrando nueva planta - COMPLETA -
@app.route('/planta', methods=['POST'])
def formAddPlanta():
    if request.method == 'POST':
        nombre      = request.form['nombre']
        ncientifico = request.form['ncientifico']
        tipo        = request.form['tipo']
        luz         = request.form['luz']
        frec_riego  = request.form['frec_riego']
        stock       = request.form['stock']
        
        
        if(request.files['foto'] !=''):
            file     = request.files['foto'] #recibiendo el archivo
            nuevoNombreFile = recibeFoto(file) #Llamado la funcion que procesa la imagen
            resultData = registrarPlanta(nombre, ncientifico, tipo, luz, frec_riego, stock, nuevoNombreFile)
            if(resultData ==1):
                return render_template('public/layout.html', miData = listaPlantas(), msg='Nueva planta guardada!', tipo=1)
            else:
                return render_template('public/layout.html', msg = 'Metodo HTTP incorrecto', tipo=1)   
        else:
            return render_template('public/layout.html', msg = 'Debe cargar una foto', tipo=1)
            

#Consulta de registro para actualizar
@app.route('/form-update-planta/<string:id>', methods=['GET','POST'])
def formViewUpdate(id):
    if request.method == 'GET':
        resultData = updatePlanta(id)
        if resultData:
            return render_template('public/acciones/update.html',  dataInfo = resultData)
        else:
            return render_template('public/layout.html', miData = listaPlantas(), msg='No existe la planta', tipo= 1)
    else:
        return render_template('public/layout.html', miData = listaPlantas(), msg = 'Metodo HTTP incorrecto', tipo=1)          
 
 #Consultar un registro -COMPLETA- 
 # puede acceder a un registro y volver a la lista
@app.route('/ver-detalles-de-planta/<int:idPlanta>', methods=['GET', 'POST'])
def viewDetallePlanta(idPlanta):
    msg =''
    if request.method == 'GET':
        resultData = detallesdePlanta(idPlanta)
        #cuando se modifiquen nombres de campos sql, corregir view.html
        if resultData:
            return render_template('public/acciones/view.html', infoPlanta = resultData, msg='Detalles de planta', tipo=1)
        else:
            return render_template('public/acciones/layout.html', msg='No existe el registro buscado', tipo=1)
    return redirect(url_for('inicio'))
    
#Trabajando aun en la vista de update
@app.route('/actualizar-planta/<string:idPlanta>', methods=['POST'])
def  formActualizarPlanta(idPlanta):
    if request.method == 'POST':
        nombre      = request.form['nombre']
        ncientifico = request.form['ncientifico']
        tipo        = request.form['tipo']
        luz         = request.form['luz']
        frec_riego  = request.form['frec_riego']
        stock       = request.form['stock']
        
        # Verificar si se envió una foto
        foto_planta = None
        if 'foto' in request.files and request.files['foto'].filename != '':
            file = request.files['foto']
            foto_planta = recibeFoto(file)

        # Llamar a la función para actualizar una planta
        resultData = recibeActualizarPlanta(
            nombre, ncientifico, tipo, luz, frec_riego, stock, foto_planta, idPlanta
        )
        
        if(resultData ==1):
            return render_template('public/layout.html', miData = listaPlantas(), msg='Datos de la Planta actualizados', tipo=1)
        else:
            return render_template('public/layout.html', miData = listaPlantas(), msg='No se pudo actualizar', tipo=1)


#Eliminar planta
@app.route('/borrar-planta', methods=['GET', 'POST'])
def formViewBorrarPlanta():
    if request.method == 'POST':
        idPlanta         = request.form['id']
        nombreFoto      = request.form['nombreFoto']
        resultData      = eliminarPlanta(idPlanta, nombreFoto)

        if resultData ==1:
            #Nota: retorno solo un json y no una vista para evitar refescar la vista
            return jsonify([1])
            #return jsonify(["respuesta", 1])
        else: 
            return jsonify([0])




def eliminarPlanta(idPlanta='', nombreFoto=''):
        
    conexion_MySQLdb = connectionBD() #Hago instancia a mi conexion desde la funcion
    cur              = conexion_MySQLdb.cursor(dictionary=True)
    
    cur.execute('DELETE FROM plantas WHERE id=%s', (idPlanta,))
    conexion_MySQLdb.commit()
    resultado_eliminar = cur.rowcount #retorna 1 o 0
    #print(resultado_eliminar)
    
    basepath = os.path.dirname (__file__) #
    url_File = os.path.join (basepath, 'static/assets/fotos_plantas', nombreFoto)
    os.remove(url_File) #Borrar foto desde la carpeta
    #os.unlink(url_File) #Otra forma de borrar archivos en una carpeta
    

    return resultado_eliminar


def recibeFoto(file):
    basepath = os.path.dirname (__file__) #La ruta donde se encuentra el archivo actual
    filename = secure_filename(file.filename) #Nombre original del archivo

    #capturando extensión del archivo ejemplo: (.png, .jpg, .pdf ...etc)
    extension           = os.path.splitext(filename)[1]
    nuevoNombreFile     = stringAleatorio() + extension
    #print(nuevoNombreFile)
        
    upload_path = os.path.join (basepath, 'static/assets/fotos_plantas', nuevoNombreFile) 
    file.save(upload_path)

    return nuevoNombreFile

       
#Redireccionando cuando la página no existe
@app.errorhandler(404)
def not_found(error):
    return redirect(url_for('inicio'))

#inicio
if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)