from .tarif import Tarif, TarifCreate, TarifRead, TarifUpdate
from .client import Client, ClientCreate, ClientRead, ClientUpdate, ClientWithTarif

__all__ = [
    "Tarif", "TarifCreate", "TarifRead", "TarifUpdate",
    "Client", "ClientCreate", "ClientRead", "ClientUpdate", "ClientWithTarif",
]
from .employee import Employee
