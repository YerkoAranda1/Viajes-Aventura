from usuario import Usuario


class Cliente(Usuario):

    def __init__(self, id, nombre, correo, password=None,
                 salt=None, password_hash=None):

        super().__init__(
            id, nombre, correo, password,
            "Cliente", salt, password_hash
        )