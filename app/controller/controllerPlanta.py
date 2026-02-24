from random import sample
from conexionBD import connectionBD

# LISTAR PLANTAS
def listaPlantas():
    with connectionBD() as conexion:
        with conexion.cursor(dictionary=True) as cursor:
            querySQL = "SELECT * FROM plantas ORDER BY id DESC"
            cursor.execute(querySQL)
            return cursor.fetchall()

# OBTENER PLANTA POR ID
def updatePlanta(id=''):
    with connectionBD() as conexion:
        with conexion.cursor(dictionary=True) as cursor:
            cursor.execute(
                "SELECT * FROM plantas WHERE id = %s LIMIT 1",
                (id,)
            )
            return cursor.fetchone()

# REGISTRAR PLANTA
def registrarPlanta(nombre='', ncientifico='', tipo='', luz='',
                     frec_riego='', stock='', nuevoNombreFile=''):
    with connectionBD() as conexion:
        with conexion.cursor(dictionary=True) as cursor:
            sql = """
                INSERT INTO plantas
                (nombre, ncientifico, tipo, luz, frec_riego, stock, foto)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            valores = (
                nombre, ncientifico, tipo,
                luz, frec_riego, stock,
                nuevoNombreFile
            )

            cursor.execute(sql, valores)
            conexion.commit()

            return cursor.rowcount

# DETALLES DE PLANTA
def detallesdePlanta(idPlanta):
    with connectionBD() as conexion:
        with conexion.cursor(dictionary=True) as cursor:
            cursor.execute(
                "SELECT * FROM plantas WHERE id = %s",
                (idPlanta,)
            )
            return cursor.fetchone()

# ACTUALIZAR PLANTA
def recibeActualizarPlanta(nombre, ncientifico, tipo, luz,
                            frec_riego, stock, foto_Planta, idPlanta):
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cur:

                query = """
                    UPDATE plantas
                    SET 
                        nombre = %s,
                        ncientifico = %s,
                        tipo = %s,
                        luz = %s,
                        frec_riego = %s,
                        stock = %s
                """

                params = [
                    nombre, ncientifico,
                    tipo, luz,
                    frec_riego, stock
                ]

                # Si hay nueva foto
                if foto_Planta:
                    query += ", foto = %s"
                    params.append(foto_Planta)

                query += " WHERE id = %s"
                params.append(idPlanta)

                cur.execute(query, params)
                conexion.commit()

                return cur.rowcount or 0

    except Exception as e:
        print(f"Error en recibeActualizarPlanta: {e}")
        return 0


# GENERAR STRING ALEATORIO
def stringAleatorio():
    caracteres = "0123456789abcdefghijklmnopqrstuvwxyz_"
    longitud = 20
    secuencia = caracteres.upper()
    resultado = sample(secuencia, longitud)
    return "".join(resultado)
