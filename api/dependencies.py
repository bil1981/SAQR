"""Dépendances FastAPI partagées (injection de session de base de données, etc.)."""

from data.unit_of_work import UnitOfWork


def get_unit_of_work():
    """Fournit une UnitOfWork (une connexion dédiée) par requête HTTP.

    Chaque requête obtient ainsi sa propre session de base de données, isolée
    de celle des autres utilisateurs connectés en même temps. La connexion est
    toujours restituée au pool en fin de requête, que celle-ci se termine en
    succès ou par une exception (gérée par UnitOfWork.__exit__).
    """
    with UnitOfWork() as uow:
        yield uow
