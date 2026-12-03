# Perfis de pessoas que interagem com o sistema ferroviário.

from abc import ABC, abstractmethod


class Pessoa(ABC):
    # Abstração dos dados comuns aos perfis do sistema.

    def __init__(self, nome: str, documento: str, email: str, telefone: str) -> None:
        self.nome = nome
        self.documento = documento
        self.email = email
        self.telefone = telefone

    @staticmethod
    def _texto_obrigatorio(valor: str, campo: str) -> str:
        texto = valor.strip()
        if not texto:
            raise ValueError(f"{campo} é obrigatório.")
        return texto

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, valor: str) -> None:
        self._nome = self._texto_obrigatorio(valor, "Nome")

    @property
    def documento(self) -> str:
        return self._documento

    @documento.setter
    def documento(self, valor: str) -> None:
        self._documento = self._texto_obrigatorio(valor, "Documento")

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, valor: str) -> None:
        email = self._texto_obrigatorio(valor, "E-mail")
        if "@" not in email:
            raise ValueError("Informe um e-mail válido.")
        self._email = email

    @property
    def telefone(self) -> str:
        return self._telefone

    @telefone.setter
    def telefone(self, valor: str) -> None:
        self._telefone = self._texto_obrigatorio(valor, "Telefone")

    @property
    @abstractmethod
    def perfil(self) -> str:
        raise NotImplementedError("A subclasse deve informar o perfil concreto.")


class Cliente(Pessoa):
    # Titular da passagem, com acesso às próprias compras.

    @property
    def perfil(self) -> str:
        return "cliente"


class Atendente(Pessoa):
    # Perfil que realiza vendas e atendimento de passagens.

    @property
    def perfil(self) -> str:
        return "atendente"


class OperadorTrafego(Pessoa):
    # Perfil que cadastra viagens e seus dados operacionais.

    @property
    def perfil(self) -> str:
        return "tráfego"

