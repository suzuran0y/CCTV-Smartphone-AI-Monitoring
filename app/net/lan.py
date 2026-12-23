"""Select local IPv4 addresses for CamFlow without trusting the Internet route."""
import ipaddress
import socket


# IPv4Address.is_private also covers loopback, link-local and benchmarking
# ranges. Some VPNs route all Internet traffic through a 198.18.0.0/15 tunnel.
LAN_NETWORKS = tuple(ipaddress.ip_network(cidr) for cidr in (
    "192.168.0.0/16", "10.0.0.0/8", "172.16.0.0/12",
))


def _local_addresses():
    try:
        entries = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET, socket.SOCK_DGRAM)
    except OSError:
        entries = ()
    for *_, endpoint in entries:
        # A hostname can also resolve to a stale or non-local DNS record.
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
                probe.bind((endpoint[0], 0))
                yield endpoint[0]
        except OSError:
            continue
    # On some systems the hostname resolves only to loopback. A UDP connect
    # selects a source address without transmitting a packet.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("8.8.8.8", 80))
            yield probe.getsockname()[0]
    except OSError:
        pass


def camera_addresses(bind_ip, port):
    """Return only addresses the active listener can serve, in resolver order."""
    listener = ipaddress.ip_address(bind_ip)
    if listener.version != 4 or listener.is_loopback:
        return []
    if not listener.is_unspecified:
        return [f"{listener}:{port}"]
    return [f"{ip}:{port}" for ip in dict.fromkeys(_local_addresses())
            if any(ipaddress.IPv4Address(ip) in network for network in LAN_NETWORKS)]
