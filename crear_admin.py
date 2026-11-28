import sqlite3
from getpass import getpass
from conexion import conectar, preparar_tablas
from administrador import Administrador


def crear_administrador():

    conexion = None

    nombre = input("Nombre del administrador: ").strip()
    correo = input("Correo: ").strip().lower()
    password = getpass("Contraseña: ")
    confirmar = getpass("Confirmar contraseña: ")

    if not nombre or "@" not in correo:
        print("Datos no válidos.")
        return

    if len(password) < 8:
        print("La contraseña debe tener al menos 8 caracteres.")
        return

    if password != confirmar:
        print("Las contraseñas no coinciden.")
        return

    try:
        admin = Administrador(None, nombre, correo, password)

        conexion = conectar()
        cursor = conexion.cursor()

        sql_insert = """
            INSERT INTO Usuarios
            (nombre, correo, password_hash, salt, rol)
            VALUES (?, ?, ?, ?, ?)
        """

        cursor.execute(sql_insert, (
            admin.nombre,
            admin.correo,
            admin.password_hash,
            admin.salt,
            admin.rol
        ))

        conexion.commit()

        print("Administrador creado correctamente.")

    except sqlite3.Error as e:
        print(f"Error al crear administrador: {e}")

    finally:
        if conexion:
            conexion.close()


if __name__ == "__main__":
    if preparar_tablas():
        crear_administrador()