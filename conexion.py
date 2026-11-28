
import sqlite3


def conectar():
    conexion = sqlite3.connect("viajes.db")
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def preparar_tablas():
    conexion = None

    try:
        conexion = conectar()
        cursor = conexion.cursor()

        # Tabla Usuarios
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                correo TEXT UNIQUE NOT NULL COLLATE NOCASE,
                password_hash BLOB NOT NULL,
                salt BLOB NOT NULL,
                rol TEXT NOT NULL DEFAULT 'Cliente',
                intentos_fallidos INTEGER NOT NULL DEFAULT 0,
                CHECK (rol IN ('Administrador', 'Cliente'))
            )
        """)

        # Tabla Destinos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Destinos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT NOT NULL,
                ubicacion TEXT NOT NULL,
                valor_base INTEGER NOT NULL,
                disponible INTEGER NOT NULL DEFAULT 1,
                CHECK (valor_base > 0),
                CHECK (disponible IN (0, 1))
            )
        """)

        # Tabla Paquetes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Paquetes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT NOT NULL,
                fecha_inicio TEXT NOT NULL,
                fecha_fin TEXT NOT NULL,
                precio_total INTEGER NOT NULL,
                cupos_totales INTEGER NOT NULL,
                cupos_disponibles INTEGER NOT NULL,
                CHECK (precio_total > 0),
                CHECK (fecha_inicio < fecha_fin),
                CHECK (cupos_totales > 0),
                CHECK (cupos_disponibles >= 0),
                CHECK (cupos_disponibles <= cupos_totales)
            )
        """)

        # Tabla DetallePaquete
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS DetallePaquete (
                paquete_id INTEGER NOT NULL,
                destino_id INTEGER NOT NULL,

                PRIMARY KEY (paquete_id, destino_id),

                FOREIGN KEY (paquete_id)
                    REFERENCES Paquetes(id) ON DELETE CASCADE,

                FOREIGN KEY (destino_id)
                    REFERENCES Destinos(id) ON DELETE RESTRICT
            )
        """)

        # Tabla Reservas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Reservas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                paquete_id INTEGER NOT NULL,
                fecha_reserva TEXT NOT NULL,
                cantidad_personas INTEGER NOT NULL,
                total INTEGER NOT NULL,
                estado TEXT NOT NULL DEFAULT 'Confirmada',

                FOREIGN KEY (cliente_id)
                    REFERENCES Usuarios(id) ON DELETE RESTRICT,

                FOREIGN KEY (paquete_id)
                    REFERENCES Paquetes(id) ON DELETE RESTRICT,

                CHECK (cantidad_personas > 0),
                CHECK (total > 0),
                CHECK (estado IN ('Confirmada', 'Cancelada'))
            )
        """)

        conexion.commit()
        print("Base de datos preparada correctamente.")
        return True

    except sqlite3.Error as e:
        if conexion:
            conexion.rollback()

        print(f"Error al preparar la base de datos: {e}")
        return False

    finally:
        if conexion:
            conexion.close()


if __name__ == "__main__":
    preparar_tablas()
