
import hashlib
import secrets
import hmac


class Usuario:

    ITERACIONES = 600_000

    def __init__(self, id, nombre, correo, password=None,
                 rol="Cliente", salt=None, password_hash=None):

        self.id = id
        self.nombre = nombre
        self.correo = correo
        self.rol = rol

        # Usuario recuperado desde la base de datos
        if salt is not None and password_hash is not None:
            self.__salt = salt
            self.__password_hash = password_hash

        # Usuario nuevo
        elif password is not None:
            self.__salt = secrets.token_bytes(16)
            self.__password_hash = self.generar_hash(password)

        else:
            raise ValueError("Se requieren credenciales.")

    @property
    def salt(self):
        return self.__salt

    @property
    def password_hash(self):
        return self.__password_hash

    def generar_hash(self, password):

        password_bytes = password.encode("utf-8")

        return hashlib.pbkdf2_hmac(
            "sha256",
            password_bytes,
            self.__salt,
            self.ITERACIONES
        )

    def verificar_password(self, password):

        nuevo_hash = self.generar_hash(password)

        return hmac.compare_digest(
            self.__password_hash,
            nuevo_hash
        )

    def cambiar_password(self, nueva_password):

        self.__salt = secrets.token_bytes(16)
        self.__password_hash = self.generar_hash(nueva_password)

    def mostrar_datos(self):

        print("\n--- Datos del usuario ---")
        print("ID:", self.id)
        print("Nombre:", self.nombre)
        print("Correo:", self.correo)
        print("Rol:", self.rol)
        print("Contraseña: ********")
