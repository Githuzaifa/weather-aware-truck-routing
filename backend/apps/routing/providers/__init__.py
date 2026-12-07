from .osrm import OsrmProvider


def get_routing_provider():
    return OsrmProvider()
