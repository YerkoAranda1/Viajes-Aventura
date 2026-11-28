
import sqlite3
from datetime import date
from conexion import conectar


class PaqueteTuristico:

    def __init__(self, id, nombre, descripcion,
                 fecha_inicio, fecha_fin, precio_total,
                 cupos_totales, cupos_disponibles):

        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.precio_total = precio_total
        self.cupos_totales = cupos_totales
        self.cupos_disponibles = cupos_disponibles

    # Calcular costo del paquete
    def calcular_costo(self, destinos):

        total = 0

        for destino in destinos:
            total += destino.valor_base

        return total

    # CREATE
    def crear_paquete(self, destinos):

        conexion = None

        try:
            if not self.nombre.strip():
                raise ValueError("Debe ingresar un nombre.")

            if not destinos:
                raise ValueError("Debe seleccionar al menos un destino.")

            inicio = date.fromisoformat(self.fecha_inicio)
            fin = date.fromisoformat(self.fecha_fin)

            if inicio < date.today():
                raise ValueError("La fecha de inicio ya pasó.")

            if inicio >= fin:
                raise ValueError("Las fechas no son válidas.")

            if self.cupos_totales <= 0:
                raise ValueError("Los cupos deben ser mayores a cero.")

            conexion = conectar()
            cursor = conexion.cursor()

            # Iniciar transacción
            cursor.execute("BEGIN IMMEDIATE")

            destinos_validos = []
            ids_destinos = []

            from destino import Destino

            # Verificar los destinos en la base de datos
            for destino in destinos:

                if destino.id in ids_destinos:
                    raise ValueError("No puede repetir destinos.")

                cursor.execute("""
                    SELECT id, nombre, descripcion,
                           ubicacion, valor_base, disponible
                    FROM Destinos
                    WHERE id = ? AND disponible = 1
                """, (destino.id,))

                fila = cursor.fetchone()

                if fila is None:
                    raise ValueError("Destino no disponible.")

                ids_destinos.append(destino.id)
                destinos_validos.append(Destino(*fila))

            self.precio_total = self.calcular_costo(
                destinos_validos
            )

            self.cupos_disponibles = self.cupos_totales

            sql_insert = """
                INSERT INTO Paquetes
                (nombre, descripcion, fecha_inicio,
                 fecha_fin, precio_total, cupos_totales,
                 cupos_disponibles)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """

            cursor.execute(sql_insert, (
                self.nombre,
                self.descripcion,
                self.fecha_inicio,
                self.fecha_fin,
                self.precio_total,
                self.cupos_totales,
                self.cupos_disponibles
            ))

            paquete_id = cursor.lastrowid

            # Asociar los destinos al paquete
            for destino in destinos_validos:

                sql_detalle = """
                    INSERT INTO DetallePaquete
                    (paquete_id, destino_id)
                    VALUES (?, ?)
                """

                cursor.execute(sql_detalle, (
                    paquete_id,
                    destino.id
                ))

            conexion.commit()

            self.id = paquete_id

            print("Paquete creado correctamente.")
            return True

        except ValueError as e:
            if conexion:
                conexion.rollback()

            print(f"Error de validación: {e}")
            return False

        except sqlite3.Error as e:
            if conexion:
                conexion.rollback()

            print(f"Error al crear paquete: {e}")
            return False

        finally:
            if conexion:
                conexion.close()

    # READ
    @classmethod
    def listar_paquetes(cls):

        conexion = None
        lista_paquetes = []

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_read = """
                SELECT id, nombre, descripcion,
                       fecha_inicio, fecha_fin,
                       precio_total, cupos_totales,
                       cupos_disponibles
                FROM Paquetes
            """

            cursor.execute(sql_read)
            resultados = cursor.fetchall()

            for fila in resultados:

                paquete = cls(
                    fila[0],
                    fila[1],
                    fila[2],
                    fila[3],
                    fila[4],
                    fila[5],
                    fila[6],
                    fila[7]
                )

                lista_paquetes.append(paquete)

            return lista_paquetes

        except sqlite3.Error as e:
            print(f"Error al listar paquetes: {e}")
            return []

        finally:
            if conexion:
                conexion.close()

    # Consultar disponibilidad
    def consultar_disponibilidad(self, cantidad_personas):

        conexion = None

        if cantidad_personas <= 0:
            return False

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_read = """
                SELECT cupos_disponibles, fecha_inicio
                FROM Paquetes
                WHERE id = ?
            """

            cursor.execute(sql_read, (self.id,))
            fila = cursor.fetchone()

            if fila is None:
                return False

            cupos = fila[0]
            inicio = date.fromisoformat(fila[1])

            return (
                cupos >= cantidad_personas
                and inicio >= date.today()
            )

        except (sqlite3.Error, ValueError) as e:
            print(f"Error al consultar disponibilidad: {e}")
            return False

        finally:
            if conexion:
                conexion.close()


    # UPDATE
    def actualizar_paquete(self, nombre, descripcion,
                           fecha_inicio, fecha_fin,
                           cupos_totales, destinos):

        conexion = None

        try:
            if not nombre.strip():
                raise ValueError("Debe ingresar un nombre.")

            if not destinos:
                raise ValueError("Debe seleccionar destinos.")

            inicio = date.fromisoformat(fecha_inicio)
            fin = date.fromisoformat(fecha_fin)

            if inicio < date.today() or inicio >= fin:
                raise ValueError("Las fechas no son válidas.")

            if cupos_totales <= 0:
                raise ValueError("Los cupos deben ser mayores a cero.")

            conexion = conectar()
            cursor = conexion.cursor()

            cursor.execute("BEGIN IMMEDIATE")

            # Verificar que el paquete exista
            cursor.execute("""
                SELECT id FROM Paquetes
                WHERE id = ?
            """, (self.id,))

            if cursor.fetchone() is None:
                raise ValueError("Paquete no encontrado.")

            # Verificar si existen reservas
            cursor.execute("""
                SELECT COUNT(*) FROM Reservas
                WHERE paquete_id = ?
            """, (self.id,))

            cantidad_reservas = cursor.fetchone()[0]

            if cantidad_reservas > 0:
                raise ValueError("El paquete tiene reservas asociadas.")

            # Validar destinos y obtener sus precios
            ids_destinos = []
            precio_total = 0

            for destino in destinos:

                if destino.id in ids_destinos:
                    raise ValueError("No puede repetir destinos.")

                cursor.execute("""
                    SELECT valor_base FROM Destinos
                    WHERE id = ? AND disponible = 1
                """, (destino.id,))

                fila = cursor.fetchone()

                if fila is None:
                    raise ValueError("Destino no disponible.")

                precio_total += fila[0]
                ids_destinos.append(destino.id)

            sql_update = """
                UPDATE Paquetes
                SET nombre = ?,
                    descripcion = ?,
                    fecha_inicio = ?,
                    fecha_fin = ?,
                    precio_total = ?,
                    cupos_totales = ?,
                    cupos_disponibles = ?
                WHERE id = ?
            """

            cursor.execute(sql_update, (
                nombre,
                descripcion,
                fecha_inicio,
                fecha_fin,
                precio_total,
                cupos_totales,
                cupos_totales,
                self.id
            ))

            # Eliminar asociaciones anteriores
            cursor.execute("""
                DELETE FROM DetallePaquete
                WHERE paquete_id = ?
            """, (self.id,))

            # Registrar nuevas asociaciones
            for destino_id in ids_destinos:

                cursor.execute("""
                    INSERT INTO DetallePaquete
                    (paquete_id, destino_id)
                    VALUES (?, ?)
                """, (self.id, destino_id))

            conexion.commit()

            self.nombre = nombre
            self.descripcion = descripcion
            self.fecha_inicio = fecha_inicio
            self.fecha_fin = fecha_fin
            self.precio_total = precio_total
            self.cupos_totales = cupos_totales
            self.cupos_disponibles = cupos_totales

            print("Paquete actualizado correctamente.")
            return True

        except (sqlite3.Error, ValueError) as e:
            if conexion:
                conexion.rollback()

            print(f"Error al actualizar paquete: {e}")
            return False

        finally:
            if conexion:
                conexion.close()


    # DELETE
    def eliminar_paquete(self):

        conexion = None

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_delete = """
                DELETE FROM Paquetes
                WHERE id = ?
            """

            cursor.execute(sql_delete, (self.id,))

            if cursor.rowcount == 0:
                print("Paquete no encontrado.")
                return False

            conexion.commit()

            print("Paquete eliminado correctamente.")
            return True

        except sqlite3.IntegrityError:
            if conexion:
                conexion.rollback()

            print("No se puede eliminar un paquete con reservas.")
            return False

        except sqlite3.Error as e:
            if conexion:
                conexion.rollback()

            print(f"Error al eliminar paquete: {e}")
            return False

        finally:
            if conexion:
                conexion.close()



    def listar_destinos_paquete(self):

        from destino import Destino

        conexion = None
        lista_destinos = []

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_read = """
                SELECT d.id, d.nombre, d.descripcion,
                       d.ubicacion, d.valor_base,
                       d.disponible
                FROM Destinos d
                JOIN DetallePaquete dp
                    ON d.id = dp.destino_id
                WHERE dp.paquete_id = ?
            """

            cursor.execute(sql_read, (self.id,))

            resultados = cursor.fetchall()

            for fila in resultados:

                destino = Destino(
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
            print(f"Error al consultar destinos: {e}")
            return []

        finally:
            if conexion:
                conexion.close()

