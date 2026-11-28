import sqlite3
from conexion import conectar


class DetallePaquete:

    def __init__(self, paquete_id, destino_id):

        self.paquete_id = paquete_id
        self.destino_id = destino_id

    @classmethod
    def listar_detalles(cls, paquete_id):

        conexion = None
        lista_detalles = []

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_read = """
                SELECT paquete_id, destino_id
                FROM DetallePaquete
                WHERE paquete_id = ?
            """

            cursor.execute(sql_read, (paquete_id,))

            resultados = cursor.fetchall()

            for fila in resultados:

                detalle = cls(fila[0], fila[1])
                lista_detalles.append(detalle)

            return lista_detalles

        except sqlite3.Error as e:
            print(f"Error al listar detalles: {e}")
            return []

        finally:
            if conexion:
                conexion.close()