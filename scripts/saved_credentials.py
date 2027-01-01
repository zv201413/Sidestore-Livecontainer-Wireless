"""Store saved account passwords in the operating system's credential store."""


class CredentialStore:
    service = 'LCWireless'

    def __init__(self, backend=None):
        self.backend = backend

    def _backend(self):
        if self.backend is None:
            import keyring
            self.backend = keyring
        return self.backend

    def get(self, email):
        return self._backend().get_password(self.service, email.casefold())

    def set(self, email, password):
        self._backend().set_password(self.service, email.casefold(), password)

    def delete(self, email):
        backend = self._backend()
        if backend.get_password(self.service, email.casefold()) is not None:
            backend.delete_password(self.service, email.casefold())
