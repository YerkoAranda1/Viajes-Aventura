
import sqlite3
from conexion import conectar
from cliente import Cliente
from administrador import Administrador


class Autenticacion:

    MAX_INTENTOS = 3

    def registrar_usuario(self, nombre, correo, password):

        conexion = None

        nombre = nombre.strip()
        correo = correo.strip().lower()

        if not nombre or not correo:
            print("Debe completar todos los campos.")
            return False

        if "@" not in correo:
            print("Correo no válido.")
            return False

        if len(password) < 8:
            print("La contraseña debe tener al menos 8 caracteres.")
            return False

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            # Verificar si el correo existe
            sql_read = """SELECT id FROM Usuarios
                          WHERE correo = ?"""

            cursor.execute(sql_read, (correo,))

            if cursor.fetchone():
                print("El correo ya se encuentra registrado.")
                return False

            # Crear objeto Cliente
            nuevo_usuario = Cliente(
                None, nombre, correo, password
            )

            # Registrar usuario en SQLite3
            sql_insert = """
                INSERT INTO Usuarios
                (nombre, correo, password_hash, salt, rol)
                VALUES (?, ?, ?, ?, ?)
            """

            cursor.execute(sql_insert, (
                nuevo_usuario.nombre,
                nuevo_usuario.correo,
                nuevo_usuario.password_hash,
                nuevo_usuario.salt,
                nuevo_usuario.rol
            ))

            nuevo_usuario.id = cursor.lastrowid

            conexion.commit()
            print("Usuario registrado correctamente.")
            return True

        except sqlite3.Error as e:
            if conexion:
                conexion.rollback()

            print(f"Error al registrar usuario: {e}")
            return False

        finally:
            if conexion:
                conexion.close()

    def iniciar_sesion(self, correo, password):

        conexion = None
        correo = correo.strip().lower()

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            sql_read = """
                SELECT id, nombre, correo, password_hash,
                       salt, rol, intentos_fallidos
                FROM Usuarios
                WHERE correo = ?
            """

            cursor.execute(sql_read, (correo,))
            fila = cursor.fetchone()

            if fila is None:
                print("Credenciales incorrectas.")
                return None

            id, nombre, correo, password_hash, salt, rol, intentos = fila

            if intentos >= self.MAX_INTENTOS:
                print("Cuenta bloqueada por intentos fallidos.")
                return None

            # Crear objeto según el rol almacenado
            if rol == "Administrador":
                usuario = Administrador(
                    id, nombre, correo,
                    salt=salt,
                    password_hash=password_hash
                )

            else:
                usuario = Cliente(
                    id, nombre, correo,
                    salt=salt,
                    password_hash=password_hash
                )

            # Verificar contraseña
            if usuario.verificar_password(password):

                sql_update = """
                    UPDATE Usuarios
                    SET intentos_fallidos = 0
                    WHERE id = ?
                """

                cursor.execute(sql_update, (id,))
                conexion.commit()

                print("Inicio de sesión exitoso.")
                print("Bienvenido:", usuario.nombre)

                return usuario

            # Contraseña incorrecta
            intentos += 1

            sql_update = """
                UPDATE Usuarios
                SET intentos_fallidos = ?
                WHERE id = ?
            """

            cursor.execute(sql_update, (intentos, id))
            conexion.commit()

            print("Credenciales incorrectas.")
            print("Intentos restantes:",
                  self.MAX_INTENTOS - intentos)

            if intentos >= self.MAX_INTENTOS:
                print("Cuenta bloqueada.")

            return None

        except sqlite3.Error as e:
            if conexion:
                conexion.rollback()

            print(f"Error al iniciar sesión: {e}")
            return None

        finally:
            if conexion:
                conexion.close()

    def cambiar_password(self, usuario,
                         password_actual, nueva_password):

        conexion = None

        if usuario is None:
            print("Debe iniciar sesión primero.")
            return False

        if not usuario.verificar_password(password_actual):
            print("La contraseña actual es incorrecta.")
            return False

        if len(nueva_password) < 8:
            print("La contraseña debe tener al menos 8 caracteres.")
            return False

        try:
            conexion = conectar()
            cursor = conexion.cursor()

            # Generar nuevas credenciales
            nuevo_usuario = Cliente(
                usuario.id,
                usuario.nombre,
                usuario.correo,
                nueva_password
            )

            sql_update = """
                UPDATE Usuarios
                SET password_hash = ?,
                    salt = ?,
                    intentos_fallidos = 0
                WHERE id = ?
            """

            cursor.execute(sql_update, (
                nuevo_usuario.password_hash,
                nuevo_usuario.salt,
                usuario.id
            ))

            if cursor.rowcount != 1:
                conexion.rollback()
                print("Usuario no encontrado.")
                return False

            conexion.commit()

            print("Contraseña actualizada correctamente.")
            print("Debe cerrar sesión e ingresar nuevamente.")

            return True

        except sqlite3.Error as e:
            if conexion:
                conexion.rollback()

            print(f"Error al cambiar contraseña: {e}")
            return False

        finally:
            if conexion:
                conexion.close()
