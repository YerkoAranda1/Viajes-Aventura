
import sqlite3
from datetime import date
from conexion import conectar


class Reserva:

    def __init__(self, id, cliente_id, paquete_id,
                 fecha_reserva, cantidad_personas,
                 total, estado="Confirmada"):

        self.id = id
        self.cliente_id = cliente_id
        self.paquete_id = paquete_id
        self.fecha_reserva = fecha_reserva
        self.cantidad_personas = cantidad_personas
        self.total = total
        self.estado = estado

    # CREATE
    def crear_reserva(self):

        conexion = None

        try:
            if self.cantidad_personas <= 0:
                raise ValueError(
                    "La cantidad debe ser mayor a cero."
                )

            conexion = conectar()
            cursor = conexion.cursor()

            cursor.execute("BEGIN IMMEDIATE")

            # Verificar que el usuario sea un cliente
            cursor.execute("""
                SELECT id FROM Usuarios
                WHERE id = ? AND rol = 'Cliente'
            """, (self.cliente_id,))

            if cursor.fetchone() is None:
                raise ValueError("Cliente no válido.")

            # Consultar información del paquete
            cursor.execute("""
                SELECT precio_total, cupos_disponibles,
                       fecha_inicio
                FROM Paquetes
                WHERE id = ?
            """, (self.paquete_id,))

            fila = cursor.fetchone()

            if fila is None:
                raise ValueError("Paquete no encontrado.")

            precio = fila[0]
            cupos = fila[1]
            fecha_inicio = date.fromisoformat(fila[2])

            # Validar vigencia
            if fecha_inicio < date.today():
                raise ValueError("El paquete ya no está vigente.")

            # Validar disponibilidad
            if self.cantidad_personas > cupos:
                raise ValueError("No existen cupos suficientes.")

            total = precio * self.cantidad_personas
            fecha_reserva = date.today().isoformat()

            # Registrar reserva
            sql_insert = """
                INSERT INTO Reservas
                (cliente_id, paquete_id, fecha_reserva,
                 cantidad_personas, total, estado)
                VALUES (?, ?, ?, ?, ?, ?)
            """

            cursor.execute(sql_insert, (
                self.cliente_id,
                self.paquete_id,
                fecha_reserva,
                self.cantidad_personas,
                total,
                "Confirmada"
            ))

            reserva_id = cursor.lastrowid

            # Descontar cupos
            sql_update = """
                UPDATE Paquetes
                SET cupos_disponibles =
                    cupos_disponibles - ?
                WHERE id = ?
            """

            cursor.execute(sql_update, (
                self.cantidad_personas,
                self.paquete_id
            ))

            conexion.commit()

            self.id = reserva_id
            self.total = total
            self.fecha_reserva = fecha_reserva
            self.estado = "Confirmada"

            print("Reserva registrada correctamente.")
            print("Número de reserva:", self.id)
            print("Total:", self.total)

            return True

        except (sqlite3.Error, ValueError) as e:
            if conexion:
                conexion.rollback()

            print(f"Error al crear reserva: {e}")
            return False

        finally:
            if conexion:
                conexion.close()

    # READ - Administrador
    @classmethod
    def listar_reservas(cls):

        conexion = None
        lista_reservas = []

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_read = """
                SELECT id, cliente_id, paquete_id,
                       fecha_reserva, cantidad_personas,
                       total, estado
                FROM Reservas
            """

            cursor.execute(sql_read)
            resultados = cursor.fetchall()

            for fila in resultados:

                reserva = cls(
                    fila[0],
                    fila[1],
                    fila[2],
                    fila[3],
                    fila[4],
                    fila[5],
                    fila[6]
                )

                lista_reservas.append(reserva)

            return lista_reservas

        except sqlite3.Error as e:
            print(f"Error al listar reservas: {e}")
            return []

        finally:
            if conexion:
                conexion.close()

    # READ - Cliente
    @classmethod
    def ver_historial(cls, cliente_id):

        conexion = None
        lista_reservas = []

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_read = """
                SELECT id, cliente_id, paquete_id,
                       fecha_reserva, cantidad_personas,
                       total, estado
                FROM Reservas
                WHERE cliente_id = ?
            """

            cursor.execute(sql_read, (cliente_id,))
            resultados = cursor.fetchall()

            for fila in resultados:

                reserva = cls(
                    fila[0],
                    fila[1],
                    fila[2],
                    fila[3],
                    fila[4],
                    fila[5],
                    fila[6]
                )

                lista_reservas.append(reserva)

            return lista_reservas

        except sqlite3.Error as e:
            print(f"Error al consultar historial: {e}")
            return []

        finally:
            if conexion:
                conexion.close()

    # UPDATE - Cancelar reserva
    def cancelar_reserva(self):

        conexion = None

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            cursor.execute("BEGIN IMMEDIATE")

            # Consultar estado de la reserva
            cursor.execute("""
                SELECT paquete_id, cantidad_personas, estado
                FROM Reservas
                WHERE id = ?
            """, (self.id,))

            fila = cursor.fetchone()

            if fila is None:
                raise ValueError("Reserva no encontrada.")

            paquete_id = fila[0]
            cantidad = fila[1]
            estado = fila[2]

            if estado == "Cancelada":
                raise ValueError("La reserva ya fue cancelada.")

            # Cambiar estado
            cursor.execute("""
                UPDATE Reservas
                SET estado = 'Cancelada'
                WHERE id = ?
            """, (self.id,))

            # Devolver cupos
            cursor.execute("""
                UPDATE Paquetes
                SET cupos_disponibles =
                    cupos_disponibles + ?
                WHERE id = ?
            """, (cantidad, paquete_id))

            conexion.commit()

            self.estado = "Cancelada"

            print("Reserva cancelada correctamente.")
            print("Cupos restituidos:", cantidad)

            return True

        except (sqlite3.Error, ValueError) as e:
            if conexion:
                conexion.rollback()

            print(f"Error al cancelar reserva: {e}")
            return False

        finally:
            if conexion:
                conexion.close()
