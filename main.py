
# Fase 4 - Practicas simuladas
# Sistema Integral de Gestion de Clientes, Servicios y Reservas
# Empresa: Software FJ
# Estudiante: Karen Tatiana Noy Ramirez
# Curso: Programacion - 213023

# Importacion de librerias
from abc import ABC, abstractmethod
import logging
import math
import re

# Configuracion del archivo de registro de eventos y errores
logging.basicConfig(
    filename="registro_eventos.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

# Excepcion general del sistema
class ErrorSistema(Exception):
    pass

# Excepcion para datos invalidos
class DatosInvalidosError(ErrorSistema):
    pass

# Excepcion para servicios no disponibles
class ServicioNoDisponibleError(ErrorSistema):
    pass

# Excepcion para reservas incorrectas
class ReservaError(ErrorSistema):
    pass

# Excepcion para operaciones no permitidas
class OperacionNoPermitidaError(ErrorSistema):
    pass


# Clase abstracta que representa las entidades del sistema
class Entidad(ABC):

    # Constructor de la clase
    def __init__(self, identificador):
        if not isinstance(identificador, str) or not identificador.strip():
            raise DatosInvalidosError("El identificador no es valido.")

        self._identificador = identificador.strip()

    # Propiedad para consultar el identificador
    @property
    def identificador(self):
        return self._identificador

    # Metodo abstracto para describir una entidad
    @abstractmethod
    def describir(self):
        pass


# Clase Cliente que hereda de Entidad
class Cliente(Entidad):

    # Constructor de la clase Cliente
    def __init__(self, identificador, nombre, correo, telefono):
        super().__init__(identificador)

        # Validacion del nombre
        if not isinstance(nombre, str) or not nombre.strip():
            raise DatosInvalidosError("El nombre es obligatorio.")

        # Validacion del correo electronico
        if not isinstance(correo, str) or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", correo
        ):
            raise DatosInvalidosError("El correo electronico no es valido.")

        # Validacion del numero de telefono
        if not isinstance(telefono, str) or not re.fullmatch(
            r"[0-9]{10}", telefono
        ):
            raise DatosInvalidosError("El telefono debe tener 10 digitos.")

        # Encapsulacion de los datos personales
        self.__nombre = nombre.strip()
        self.__correo = correo
        self.__telefono = telefono

    # Propiedad para consultar el nombre
    @property
    def nombre(self):
        return self.__nombre

    # Propiedad para consultar el correo
    @property
    def correo(self):
        return self.__correo

    # Propiedad para consultar el telefono
    @property
    def telefono(self):
        return self.__telefono

    # Sobrescritura del metodo abstracto
    def describir(self):
        return (
            f"Cliente: {self.__nombre} | "
            f"ID: {self.identificador} | "
            f"Correo: {self.__correo} | "
            f"Telefono: {self.__telefono}"
        )


# Clase abstracta Servicio
class Servicio(Entidad):

    # Constructor de la clase Servicio
    def __init__(self, identificador, nombre, tarifa):
        super().__init__(identificador)

        # Validacion del nombre del servicio
        if not isinstance(nombre, str) or not nombre.strip():
            raise DatosInvalidosError("El nombre del servicio es obligatorio.")

        # Validacion de la tarifa
        if (
            isinstance(tarifa, bool)
            or not isinstance(tarifa, (int, float))
            or not math.isfinite(tarifa)
            or tarifa <= 0
        ):
            raise DatosInvalidosError("La tarifa debe ser un numero positivo.")

        self._nombre = nombre.strip()
        self._tarifa = tarifa
        self._disponible = True

    # Propiedad para consultar la disponibilidad
    @property
    def disponible(self):
        return self._disponible

    # Metodo para cambiar la disponibilidad
    def cambiar_disponibilidad(self, estado):
        if not isinstance(estado, bool):
            raise DatosInvalidosError("El estado debe ser verdadero o falso.")

        self._disponible = estado

    # Metodo abstracto para validar parametros
    @abstractmethod
    def validar_parametros(self, duracion):
        pass

    # Metodo abstracto para calcular costos
    @abstractmethod
    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        pass

    # Metodo para validar la duracion
    def validar_duracion(self, duracion):
        if (
            isinstance(duracion, bool)
            or not isinstance(duracion, (int, float))
            or not math.isfinite(duracion)
            or duracion <= 0
        ):
            raise DatosInvalidosError("La duracion debe ser positiva.")

    # Metodo para aplicar impuestos y descuentos opcionales
    def aplicar_ajustes(self, costo, impuesto, descuento):
        for valor in (impuesto, descuento):
            if (
                isinstance(valor, bool)
                or not isinstance(valor, (int, float))
                or not math.isfinite(valor)
                or not 0 <= valor <= 100
            ):
                raise DatosInvalidosError("Porcentaje fuera del rango permitido.")

        total = costo * (1 - descuento / 100)
        total = total * (1 + impuesto / 100)

        if not math.isfinite(total) or total < 0:
            raise DatosInvalidosError("El costo calculado no es valido.")

        return round(total, 2)


# Servicio especializado: Reserva de salas
class ReservaSala(Servicio):

    # Validacion de la duracion de la reserva
    def validar_parametros(self, duracion):
        self.validar_duracion(duracion)

        if duracion > 12:
            raise DatosInvalidosError("La sala solo puede reservarse hasta 12 horas.")

    # Calculo del costo de la sala
    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        self.validar_parametros(duracion)
        costo = self._tarifa * duracion
        return self.aplicar_ajustes(costo, impuesto, descuento)

    # Descripcion del servicio
    def describir(self):
        return f"Reserva de sala: {self._nombre} - ${self._tarifa:,.0f} por hora"


# Servicio especializado: Alquiler de equipos
class AlquilerEquipo(Servicio):

    # Validacion de la duracion del alquiler
    def validar_parametros(self, duracion):
        self.validar_duracion(duracion)

        if duracion > 72:
            raise DatosInvalidosError("El alquiler no puede superar las 72 horas.")

    # Calculo del costo del equipo
    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        self.validar_parametros(duracion)
        costo = self._tarifa * duracion
        return self.aplicar_ajustes(costo, impuesto, descuento)

    # Descripcion del servicio
    def describir(self):
        return f"Alquiler de equipo: {self._nombre} - ${self._tarifa:,.0f} por hora"


# Servicio especializado: Asesoria especializada
class AsesoriaEspecializada(Servicio):

    # Validacion de la duracion de la asesoria
    def validar_parametros(self, duracion):
        self.validar_duracion(duracion)

        if duracion > 8:
            raise DatosInvalidosError("La asesoria no puede superar las 8 horas.")

    # Calculo del costo de la asesoria
    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        self.validar_parametros(duracion)
        costo = self._tarifa * duracion
        return self.aplicar_ajustes(costo, impuesto, descuento)

    # Descripcion del servicio
    def describir(self):
        return f"Asesoria especializada: {self._nombre} - ${self._tarifa:,.0f} por hora"


# Clase encargada de gestionar las reservas
class Reserva(Entidad):

    # Constructor de la clase Reserva
    def __init__(self, identificador, cliente, servicio, duracion):
        super().__init__(identificador)

        # Validacion del cliente
        if not isinstance(cliente, Cliente):
            raise DatosInvalidosError("El cliente no es valido.")

        # Validacion del servicio
        if not isinstance(servicio, Servicio):
            raise DatosInvalidosError("El servicio no es valido.")

        # Validacion de la duracion
        servicio.validar_parametros(duracion)

        # Encapsulacion de los atributos
        self.__cliente = cliente
        self.__servicio = servicio
        self.__duracion = duracion
        self.__estado = "Pendiente"
        self.__costo = 0

    # Propiedad para consultar el estado
    @property
    def estado(self):
        return self.__estado

    # Propiedad para consultar el costo
    @property
    def costo(self):
        return self.__costo

    # Metodo para confirmar una reserva
    def confirmar(self, impuesto=0, descuento=0):

        if self.__estado != "Pendiente":
            raise OperacionNoPermitidaError(
                "Solo se pueden confirmar reservas pendientes."
            )

        if not self.__servicio.disponible:
            raise ServicioNoDisponibleError(
                "El servicio solicitado no esta disponible."
            )

        self.__costo = self.__servicio.calcular_costo(
            self.__duracion, impuesto, descuento
        )

        self.__servicio.cambiar_disponibilidad(False)
        self.__estado = "Confirmada"

        logging.info(f"Reserva {self.identificador} confirmada.")

        return self.__costo

    # Metodo para cancelar una reserva
    def cancelar(self):

        if self.__estado == "Cancelada":
            raise OperacionNoPermitidaError(
                "La reserva ya se encuentra cancelada."
            )

        if self.__estado == "Confirmada":
            self.__servicio.cambiar_disponibilidad(True)

        self.__estado = "Cancelada"

        logging.info(f"Reserva {self.identificador} cancelada.")

    # Metodo para procesar la reserva
    def procesar(self, impuesto=0, descuento=0):

        try:
            costo = self.confirmar(impuesto, descuento)

        except ErrorSistema as error:
            logging.error(
                f"Error en reserva {self.identificador}: {error}"
            )

            # Encadenamiento de excepciones
            raise ReservaError(
                "No fue posible procesar la reserva."
            ) from error

        else:
            return costo

        finally:
            logging.info(
                f"Finalizo el procesamiento de la reserva {self.identificador}."
            )

    # Metodo para describir la reserva
    def describir(self):
        return (
            f"Reserva: {self.identificador} | "
            f"Cliente: {self.__cliente.nombre} | "
            f"Servicio: {self.__servicio.describir()} | "
            f"Duracion: {self.__duracion} horas | "
            f"Estado: {self.__estado} | "
            f"Costo: ${self.__costo:,.2f}"
        )


# Clase principal para gestionar el sistema Software FJ
class SistemaGestion:

    # Constructor e inicializacion de listas internas
    def __init__(self):
        self.__clientes = []
        self.__servicios = []
        self.__reservas = []

    # Metodo para buscar elementos por identificador
    def buscar(self, lista, identificador):
        for elemento in lista:
            if elemento.identificador == identificador:
                return elemento

        raise DatosInvalidosError(
            f"No se encontro el identificador {identificador}."
        )

    # Metodo para verificar identificadores duplicados
    def verificar_duplicado(self, lista, identificador):
        for elemento in lista:
            if elemento.identificador == identificador:
                raise OperacionNoPermitidaError(
                    f"El identificador {identificador} ya existe."
                )

    # Metodo para registrar clientes
    def registrar_cliente(self, identificador, nombre, correo, telefono):

        cliente = Cliente(identificador, nombre, correo, telefono)

        self.verificar_duplicado(
            self.__clientes, cliente.identificador
        )

        self.__clientes.append(cliente)

        logging.info(f"Cliente {cliente.identificador} registrado.")

        return cliente

    # Metodo para registrar servicios
    def registrar_servicio(self, tipo, identificador, nombre, tarifa):

        # Diccionario con los tipos de servicios disponibles
        tipos = {
            "sala": ReservaSala,
            "equipo": AlquilerEquipo,
            "asesoria": AsesoriaEspecializada
        }

        if not isinstance(tipo, str) or tipo not in tipos:
            raise DatosInvalidosError("El tipo de servicio no existe.")

        servicio = tipos[tipo](identificador, nombre, tarifa)

        self.verificar_duplicado(
            self.__servicios, servicio.identificador
        )

        self.__servicios.append(servicio)

        logging.info(f"Servicio {servicio.identificador} registrado.")

        return servicio

    # Metodo para crear y procesar reservas
    def crear_reserva(
        self, identificador, id_cliente, id_servicio,
        duracion, impuesto=0, descuento=0
    ):

        cliente = self.buscar(self.__clientes, id_cliente)
        servicio = self.buscar(self.__servicios, id_servicio)

        reserva = Reserva(
            identificador, cliente, servicio, duracion
        )

        self.verificar_duplicado(
            self.__reservas, reserva.identificador
        )

        reserva.procesar(impuesto, descuento)

        self.__reservas.append(reserva)

        logging.info(f"Reserva {reserva.identificador} registrada.")

        return reserva

    # Metodo para cancelar reservas existentes
    def cancelar_reserva(self, identificador):

        reserva = self.buscar(self.__reservas, identificador)

        reserva.cancelar()

        return reserva

    # Metodo para mostrar los clientes registrados
    def mostrar_clientes(self):

        print("\n--- CLIENTES REGISTRADOS ---")

        for cliente in self.__clientes:
            print(cliente.describir())

    # Metodo para mostrar los servicios registrados
    def mostrar_servicios(self):

        print("\n--- SERVICIOS REGISTRADOS ---")

        for servicio in self.__servicios:
            estado = "Disponible" if servicio.disponible else "Ocupado"
            print(f"{servicio.describir()} | Estado: {estado}")

    # Metodo para mostrar las reservas registradas
    def mostrar_reservas(self):

        print("\n--- RESERVAS REGISTRADAS ---")

        for reserva in self.__reservas:
            print(reserva.describir())


# Funcion para ejecutar operaciones de forma segura
def ejecutar_operacion(numero, descripcion, operacion):

    print(f"\nOperacion {numero}: {descripcion}")

    try:
        resultado = operacion()

    except ErrorSistema as error:
        print(f"ERROR CONTROLADO: {error}")
        logging.exception(f"Operacion {numero}: {error}")

        if error.__cause__ is not None:
            print(f"Causa: {error.__cause__}")

    except Exception as error:
        print(f"ERROR INESPERADO: {error}")
        logging.exception(f"Operacion {numero}: {error}")

    else:
        print("Operacion realizada correctamente.")
        logging.info(f"Operacion {numero} exitosa.")

        if isinstance(resultado, Entidad):
            print(resultado.describir())

    finally:
        print("-" * 65)


# Funcion principal del programa
def main():

    # Creacion del sistema de gestion
    sistema = SistemaGestion()

    print("=" * 65)
    print("                 SOFTWARE FJ")
    print("   SISTEMA DE GESTION DE CLIENTES, SERVICIOS Y RESERVAS")
    print("=" * 65)

    logging.info("Inicio de la simulacion del sistema.")

    # Operacion 1: Registro valido de cliente
    ejecutar_operacion(1, "Registrar cliente valido", lambda:
        sistema.registrar_cliente(
            "C001", "Laura Martinez",
            "laura@gmail.com", "3101234567"
        )
    )

    # Operacion 2: Registro con correo invalido
    ejecutar_operacion(2, "Registrar cliente con correo invalido", lambda:
        sistema.registrar_cliente(
            "C002", "Carlos Perez",
            "correo_invalido", "3111234567"
        )
    )

    # Operacion 3: Registro de segundo cliente valido
    ejecutar_operacion(3, "Registrar segundo cliente valido", lambda:
        sistema.registrar_cliente(
            "C003", "Andres Gomez",
            "andres@gmail.com", "3121234567"
        )
    )

    # Operacion 4: Registro de cliente duplicado
    ejecutar_operacion(4, "Registrar cliente duplicado", lambda:
        sistema.registrar_cliente(
            "C001", "Maria Lopez",
            "maria@gmail.com", "3131234567"
        )
    )

    # Operacion 5: Creacion de servicio de sala
    ejecutar_operacion(5, "Registrar servicio de sala", lambda:
        sistema.registrar_servicio(
            "sala", "S001", "Sala de reuniones", 50000
        )
    )

    # Operacion 6: Creacion de servicio de equipos
    ejecutar_operacion(6, "Registrar alquiler de equipos", lambda:
        sistema.registrar_servicio(
            "equipo", "S002", "Computador portatil", 25000
        )
    )

    # Operacion 7: Creacion de servicio de asesoria
    ejecutar_operacion(7, "Registrar asesoria especializada", lambda:
        sistema.registrar_servicio(
            "asesoria", "S003", "Asesoria informatica", 80000
        )
    )

    # Operacion 8: Creacion de servicio con tarifa invalida
    ejecutar_operacion(8, "Registrar servicio con tarifa negativa", lambda:
        sistema.registrar_servicio(
            "sala", "S004", "Sala principal", -20000
        )
    )

    # Operacion 9: Reserva exitosa
    ejecutar_operacion(9, "Crear reserva de sala", lambda:
        sistema.crear_reserva(
            "R001", "C001", "S001", 3
        )
    )

    # Operacion 10: Reserva de servicio ocupado
    ejecutar_operacion(10, "Reservar servicio no disponible", lambda:
        sistema.crear_reserva(
            "R002", "C003", "S001", 2
        )
    )

    # Operacion 11: Reserva con duracion invalida
    ejecutar_operacion(11, "Crear reserva con duracion negativa", lambda:
        sistema.crear_reserva(
            "R003", "C001", "S002", -5
        )
    )

    # Operacion 12: Reserva con impuesto y descuento
    ejecutar_operacion(12, "Reservar equipo con impuesto y descuento", lambda:
        sistema.crear_reserva(
            "R004", "C003", "S002", 4,
            impuesto=19, descuento=10
        )
    )

    # Operacion 13: Cancelacion exitosa
    ejecutar_operacion(13, "Cancelar reserva existente", lambda:
        sistema.cancelar_reserva("R001")
    )

    # Operacion 14: Cancelacion incorrecta
    ejecutar_operacion(14, "Cancelar reserva previamente cancelada", lambda:
        sistema.cancelar_reserva("R001")
    )

    # Operacion 15: Reserva de servicio liberado
    ejecutar_operacion(15, "Reservar nuevamente la sala", lambda:
        sistema.crear_reserva(
            "R005", "C003", "S001", 2
        )
    )

    # Operacion 16: Reserva de asesoria
    ejecutar_operacion(16, "Crear reserva de asesoria especializada", lambda:
        sistema.crear_reserva(
            "R006", "C001", "S003", 2
        )
    )

    # Presentacion de los registros finales
    sistema.mostrar_clientes()
    sistema.mostrar_servicios()
    sistema.mostrar_reservas()

    print("\n" + "=" * 65)
    print("SIMULACION FINALIZADA CORRECTAMENTE")
    print("Consulte el archivo registro_eventos.log")
    print("=" * 65)

    logging.info("Simulacion finalizada correctamente.")


# Punto de entrada del programa
if __name__ == "__main__":
    main()
