
import sqlite3
from conexion import conectar


class Destino:

    def __init__(self, id, nombre, descripcion,
                 ubicacion, valor_base, disponible=True):

        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.ubicacion = ubicacion
        self.valor_base = valor_base
        self.disponible = disponible

    # CREATE
    def crear_destino(self):

        conexion = None

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_insert = """
                INSERT INTO Destinos
                (nombre, descripcion, ubicacion,
                 valor_base, disponible)
                VALUES (?, ?, ?, ?, ?)
            """

            cursor.execute(sql_insert, (
                self.nombre,
                self.descripcion,
                self.ubicacion,
                self.valor_base,
                self.disponible
            ))

            conexion.commit()
            self.id = cursor.lastrowid

            print(f"Destino {self.nombre} creado correctamente.")
            return True

        except sqlite3.Error as e:
            if conexion:
                conexion.rollback()

            print(f"Error al crear destino: {e}")
            return False

        finally:
            if conexion:
                conexion.close()

    # READ
    @classmethod
    def listar_destinos(cls):

        conexion = None
        lista_destinos = []

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_read = """
                SELECT id, nombre, descripcion,
                       ubicacion, valor_base, disponible
                FROM Destinos
            """

            cursor.execute(sql_read)
            resultados = cursor.fetchall()

            for fila in resultados:

                destino = cls(
                    fila[0],
                    fila[1],
                    fila[2],
                    fila[3],
                    fila[4],
                    bool(fila[5])
                )

                lista_destinos.append(destino)

            return lista_destinos

        except sqlite3.Error as e:
            print(f"Error al listar destinos: {e}")
            return []

        finally:
            if conexion:
                conexion.close()

    # UPDATE
    def actualizar_destino(self, nombre, descripcion,
                           ubicacion, valor_base, disponible):

        conexion = None

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_update = """
                UPDATE Destinos
                SET nombre = ?,
                    descripcion = ?,
                    ubicacion = ?,
                    valor_base = ?,
                    disponible = ?
                WHERE id = ?
            """

            cursor.execute(sql_update, (
                nombre,
                descripcion,
                ubicacion,
                valor_base,
                disponible,
                self.id
            ))

            if cursor.rowcount == 0:
                print("Destino no encontrado.")
                return False

            conexion.commit()

            self.nombre = nombre
            self.descripcion = descripcion
            self.ubicacion = ubicacion
            self.valor_base = valor_base
            self.disponible = disponible

            print("Destino actualizado correctamente.")
            return True

        except sqlite3.Error as e:
            if conexion:
                conexion.rollback()

            print(f"Error al actualizar destino: {e}")
            return False

        finally:
            if conexion:
                conexion.close()

    # DELETE
    def eliminar_destino(self):

        conexion = None

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_delete = """
                DELETE FROM Destinos
                WHERE id = ?
            """

            cursor.execute(sql_delete, (self.id,))

            if cursor.rowcount == 0:
                print("Destino no encontrado.")
                return False

            conexion.commit()

            print("Destino eliminado correctamente.")
            return True

        except sqlite3.IntegrityError:
            if conexion:
                conexion.rollback()

            print("No se puede eliminar un destino asociado a un paquete.")
            return False

        except sqlite3.Error as e:
            if conexion:
                conexion.rollback()

            print(f"Error al eliminar destino: {e}")
            return False

        finally:
            if conexion:
                conexion.close()
