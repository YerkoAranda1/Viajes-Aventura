from usuario import Usuario


class Administrador(Usuario):

    def __init__(self, id, nombre, correo, password=None,
                 salt=None, password_hash=None):

        super().__init__(
            id, nombre, correo, password,
            "Administrador", salt, password_hash
        )