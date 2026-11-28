from getpass import getpass
from conexion import preparar_tablas, conectar
from autenticacion import Autenticacion
from destino import Destino
from paqueteTuristico import PaqueteTuristico
from reserva import Reserva


def buscar_por_id(lista, id):

    for objeto in lista:
        if objeto.id == id:
            return objeto

    return None


def mostrar_destinos():

    destinos = Destino.listar_destinos()

    print("\n--- DESTINOS TURÍSTICOS ---")

    for d in destinos:
        print(f"ID: {d.id} | {d.nombre} | ${d.valor_base}")
        print("Ubicación:", d.ubicacion)
        print("Disponible:", d.disponible)
        print("-----------------------------")

    if not destinos:
        print("No existen destinos registrados.")

    return destinos


def mostrar_paquetes():

    paquetes = PaqueteTuristico.listar_paquetes()

    print("\n--- PAQUETES TURÍSTICOS ---")

    for p in paquetes:

        print("ID:", p.id)
        print("Nombre:", p.nombre)
        print("Descripción:", p.descripcion)
        print("Inicio:", p.fecha_inicio)
        print("Término:", p.fecha_fin)
        print("Precio por persona:", p.precio_total)
        print("Cupos disponibles:", p.cupos_disponibles)

        print("Destinos incluidos:")

        for d in p.listar_destinos_paquete():
            print("-", d.nombre)

        print("-----------------------------")

    if not paquetes:
        print("No existen paquetes registrados.")

    return paquetes


def mostrar_reservas(reservas):

    if not reservas:
        print("No existen reservas registradas.")

    for r in reservas:

        print("\nID Reserva:", r.id)
        print("ID Cliente:", r.cliente_id)
        print("ID Paquete:", r.paquete_id)
        print("Fecha:", r.fecha_reserva)
        print("Personas:", r.cantidad_personas)
        print("Total:", r.total)
        print("Estado:", r.estado)
        print("-----------------------------")

def menu_destinos():

    while True:

        print("\n--- GESTIÓN DE DESTINOS ---")
        print("1. Crear destino")
        print("2. Listar destinos")
        print("3. Actualizar destino")
        print("4. Eliminar destino")
        print("5. Volver")

        opcion = input("Seleccione una opción: ")

        try:

            if opcion == "1":

                nombre = input("Nombre: ").strip()
                descripcion = input("Descripción: ").strip()
                ubicacion = input("Ubicación: ").strip()
                valor = int(input("Valor base: "))

                if not nombre or not descripcion or not ubicacion:
                    raise ValueError("Debe completar los campos.")

                if valor <= 0:
                    raise ValueError("El valor debe ser positivo.")

                destino = Destino(
                    None, nombre, descripcion,
                    ubicacion, valor
                )

                destino.crear_destino()

            elif opcion == "2":

                mostrar_destinos()

            elif opcion == "3":

                destinos = mostrar_destinos()

                id = int(input("ID del destino: "))
                destino = buscar_por_id(destinos, id)

                if destino is None:
                    print("Destino no encontrado.")
                    continue

                nombre = input("Nuevo nombre: ").strip()
                descripcion = input("Descripción: ").strip()
                ubicacion = input("Ubicación: ").strip()
                valor = int(input("Nuevo valor: "))
                estado = input("¿Disponible? (s/n): ").lower()

                if not nombre or not descripcion or not ubicacion:
                    raise ValueError("Debe completar los campos.")

                if valor <= 0 or estado not in ("s", "n"):
                    raise ValueError("Datos no válidos.")

                destino.actualizar_destino(
                    nombre,
                    descripcion,
                    ubicacion,
                    valor,
                    estado == "s"
                )

            elif opcion == "4":

                destinos = mostrar_destinos()

                id = int(input("ID del destino: "))
                destino = buscar_por_id(destinos, id)

                if destino is not None:
                    destino.eliminar_destino()
                else:
                    print("Destino no encontrado.")

            elif opcion == "5":
                break

            else:
                print("Opción inválida.")

        except ValueError as e:
            print(f"Error: {e}")

def seleccionar_destinos():

    destinos = mostrar_destinos()
    seleccionados = []

    if not destinos:
        return seleccionados

    print("Ingrese los ID de los destinos.")
    print("Ingrese 0 para finalizar la selección.")

    while True:

        id = int(input("ID Destino: "))

        if id == 0:
            break

        destino = buscar_por_id(destinos, id)

        if destino is None:
            print("Destino no encontrado.")

        elif not destino.disponible:
            print("Destino no disponible.")

        elif destino in seleccionados:
            print("Destino ya seleccionado.")

        else:
            seleccionados.append(destino)
            print("Destino agregado:", destino.nombre)

    return seleccionados


def menu_paquetes():

    while True:

        print("\n--- GESTIÓN DE PAQUETES ---")
        print("1. Crear paquete")
        print("2. Listar paquetes")
        print("3. Actualizar paquete")
        print("4. Eliminar paquete")
        print("5. Volver")

        opcion = input("Seleccione una opción: ")

        try:

            if opcion == "1":

                nombre = input("Nombre: ").strip()
                descripcion = input("Descripción: ").strip()
                inicio = input("Fecha inicio (YYYY-MM-DD): ")
                fin = input("Fecha término (YYYY-MM-DD): ")
                cupos = int(input("Cantidad de cupos: "))

                destinos = seleccionar_destinos()

                paquete = PaqueteTuristico(
                    None, nombre, descripcion,
                    inicio, fin, 0, cupos, cupos
                )

                paquete.crear_paquete(destinos)

            elif opcion == "2":

                mostrar_paquetes()

            elif opcion == "3":

                paquetes = mostrar_paquetes()

                id = int(input("ID del paquete: "))
                paquete = buscar_por_id(paquetes, id)

                if paquete is None:
                    print("Paquete no encontrado.")
                    continue

                nombre = input("Nuevo nombre: ").strip()
                descripcion = input("Descripción: ").strip()
                inicio = input("Fecha inicio (YYYY-MM-DD): ")
                fin = input("Fecha término (YYYY-MM-DD): ")
                cupos = int(input("Cantidad de cupos: "))

                destinos = seleccionar_destinos()

                paquete.actualizar_paquete(
                    nombre,
                    descripcion,
                    inicio,
                    fin,
                    cupos,
                    destinos
                )

            elif opcion == "4":

                paquetes = mostrar_paquetes()

                id = int(input("ID del paquete: "))
                paquete = buscar_por_id(paquetes, id)

                if paquete is not None:
                    paquete.eliminar_paquete()
                else:
                    print("Paquete no encontrado.")

            elif opcion == "5":
                break

            else:
                print("Opción inválida.")

        except ValueError as e:
            print(f"Error: {e}")

def menu_reservas_admin():

    while True:

        print("\n--- GESTIÓN DE RESERVAS ---")
        print("1. Consultar todas las reservas")
        print("2. Cancelar reserva")
        print("3. Volver")

        opcion = input("Seleccione una opción: ")

        try:

            if opcion == "1":

                reservas = Reserva.listar_reservas()
                mostrar_reservas(reservas)

            elif opcion == "2":

                reservas = Reserva.listar_reservas()
                mostrar_reservas(reservas)

                id = int(input("ID de la reserva: "))
                reserva = buscar_por_id(reservas, id)

                if reserva is not None:

                    confirmar = input(
                        "¿Confirma cancelación? (s/n): "
                    ).lower()

                    if confirmar == "s":
                        reserva.cancelar_reserva()

                else:
                    print("Reserva no encontrada.")

            elif opcion == "3":
                break

            else:
                print("Opción inválida.")

        except ValueError as e:
            print(f"Error: {e}")

def consultar_clientes():

    import sqlite3

    conexion = None

    try:

        conexion = conectar()
        cursor = conexion.cursor()

        sql_read = """
            SELECT id, nombre, correo
            FROM Usuarios
            WHERE rol = 'Cliente'
        """

        cursor.execute(sql_read)
        resultados = cursor.fetchall()

        print("\n--- CLIENTES REGISTRADOS ---")

        for fila in resultados:

            print("ID:", fila[0])
            print("Nombre:", fila[1])
            print("Correo:", fila[2])
            print("-----------------------------")

        if not resultados:
            print("No existen clientes registrados.")

    except sqlite3.Error as e:
        print(f"Error al consultar clientes: {e}")

    finally:
        if conexion:
            conexion.close()

def realizar_reserva(usuario):

    try:

        paquetes = mostrar_paquetes()

        if not paquetes:
            return

        id = int(input("Seleccione ID del paquete: "))
        paquete = buscar_por_id(paquetes, id)

        if paquete is None:
            print("Paquete no encontrado.")
            return

        cantidad = int(input("Cantidad de personas: "))

        if not paquete.consultar_disponibilidad(cantidad):
            print("Solicitud inválida o sin disponibilidad.")
            return

        total = paquete.precio_total * cantidad

        print("\n--- RESUMEN DE RESERVA ---")
        print("Cliente:", usuario.nombre)
        print("Paquete:", paquete.nombre)
        print("Fecha inicio:", paquete.fecha_inicio)
        print("Fecha término:", paquete.fecha_fin)
        print("Personas:", cantidad)
        print("Total:", total)

        confirmar = input("¿Confirma reserva? (s/n): ").lower()

        if confirmar == "s":

            reserva = Reserva(
                None,
                usuario.id,
                paquete.id,
                None,
                cantidad,
                total
            )

            reserva.crear_reserva()

        else:
            print("Solicitud cancelada.")

    except ValueError as e:
        print(f"Error: {e}")

def menu_administrador(usuario, sistema):

    while True:

        print("\n--- MENÚ ADMINISTRADOR ---")
        print("Bienvenido:", usuario.nombre)

        print("1. Gestionar destinos")
        print("2. Gestionar paquetes")
        print("3. Gestionar reservas")
        print("4. Consultar clientes")
        print("5. Cambiar contraseña")
        print("6. Cerrar sesión")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            menu_destinos()

        elif opcion == "2":
            menu_paquetes()

        elif opcion == "3":
            menu_reservas_admin()

        elif opcion == "4":
            consultar_clientes()

        elif opcion == "5":

            actual = getpass("Contraseña actual: ")
            nueva = getpass("Nueva contraseña: ")

            if sistema.cambiar_password(
                usuario, actual, nueva
            ):
                break

        elif opcion == "6":
            print("Sesión cerrada correctamente.")
            break

        else:
            print("Opción inválida.")


def menu_cliente(usuario, sistema):

    while True:

        print("\n--- MENÚ CLIENTE ---")
        print("Bienvenido:", usuario.nombre)

        print("1. Consultar paquetes turísticos")
        print("2. Realizar reserva")
        print("3. Consultar historial")
        print("4. Cambiar contraseña")
        print("5. Cerrar sesión")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            mostrar_paquetes()

        elif opcion == "2":
            realizar_reserva(usuario)

        elif opcion == "3":

            reservas = Reserva.ver_historial(usuario.id)
            mostrar_reservas(reservas)

        elif opcion == "4":

            actual = getpass("Contraseña actual: ")
            nueva = getpass("Nueva contraseña: ")

            if sistema.cambiar_password(
                usuario, actual, nueva
            ):
                break

        elif opcion == "5":
            print("Sesión cerrada correctamente.")
            break

        else:
            print("Opción inválida.")

def main():

    if not preparar_tablas():
        return

    sistema = Autenticacion()

    while True:

        print("\n================================")
        print("        VIAJES AVENTURA")
        print("================================")
        print("1. Registrar cliente")
        print("2. Iniciar sesión")
        print("3. Salir")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":

            nombre = input("Nombre: ").strip()
            correo = input("Correo: ").strip()
            password = getpass("Contraseña: ")

            sistema.registrar_usuario(
                nombre, correo, password
            )

        elif opcion == "2":

            correo = input("Correo: ").strip()
            password = getpass("Contraseña: ")

            usuario = sistema.iniciar_sesion(
                correo, password
            )

            if usuario is not None:

                if usuario.rol == "Administrador":
                    menu_administrador(usuario, sistema)

                elif usuario.rol == "Cliente":
                    menu_cliente(usuario, sistema)

        elif opcion == "3":

            print("Gracias por utilizar Viajes Aventura.")
            break

        else:
            print("Opción inválida.")


if __name__ == "__main__":
    main()