
from reserva import Reserva
from paqueteTuristico import PaqueteTuristico


# Crear reserva para 3 personas
reserva = Reserva(
    None,
    1,
    1,
    None,
    3,
    0
)

if reserva.crear_reserva():

    print("\n--- Historial del cliente ---")

    for r in Reserva.ver_historial(1):

        print("ID Reserva:", r.id)
        print("Cliente:", r.cliente_id)
        print("Paquete:", r.paquete_id)
        print("Personas:", r.cantidad_personas)
        print("Total:", r.total)
        print("Estado:", r.estado)

    print("\n--- Cupos después de reservar ---")

    for p in PaqueteTuristico.listar_paquetes():

        if p.id == 1:
            print("Cupos disponibles:", p.cupos_disponibles)

    # Cancelar reserva
    print("\n--- Cancelación ---")

    reserva.cancelar_reserva()

    print("\n--- Cupos después de cancelar ---")

    for p in PaqueteTuristico.listar_paquetes():

        if p.id == 1:
            print("Cupos disponibles:", p.cupos_disponibles)

    # Intentar cancelar nuevamente
    print("\n--- Segunda cancelación ---")

    reserva.cancelar_reserva()
