import psutil
import socket

VIRTUAL_KEYWORDS = [
    "wsl", "vethernet", "docker", "hyper-v", "virtual", 
    "bluetooth", "loopback", "vmware", "virtualbox", "host-only", "tap", "vpn"
]

def get_network_interfaces():
    """
    Détecte et filtre les interfaces réseau pour renvoyer l'IP locale réelle
    du PC sur le réseau Wi-Fi / Ethernet domestique, en éliminant les cartes virtuelles
    (WSL, Docker, Hyper-V) directement via psutil SANS aucun sous-processus ni console PowerShell.
    """
    results = []
    try:
        net_addrs = psutil.net_if_addrs()
        net_stats = psutil.net_if_stats()
    except Exception as e:
        print(f"[NET] Erreur lecture interfaces psutil: {e}")
        return [{
            "alias": "Fallback",
            "ip": "127.0.0.1",
            "status": "Up",
            "is_virtual": False,
            "score": 0
        }]

    for alias, snics in net_addrs.items():
        stat = net_stats.get(alias)
        is_up = stat.isup if stat else False
        status_str = "Up" if is_up else "Disconnected"
        alias_lower = alias.lower()

        # Check if virtual
        is_virtual = any(k in alias_lower for k in VIRTUAL_KEYWORDS)

        for snic in snics:
            # We only care about IPv4 non-loopback
            if snic.family != socket.AF_INET:
                continue
            ip = snic.address
            if ip.startswith("127.") or ip.startswith("169.254."):
                continue

            # Prioritize physical connected adapters (Ethernet, Wi-Fi) with IP in 192.168.x or 10.x
            is_private_lan = ip.startswith("192.168.") or ip.startswith("10.") or (ip.startswith("172.") and not is_virtual)
            
            score = 0
            if not is_virtual:
                score += 50
            if is_up:
                score += 30
            if is_private_lan:
                score += 20
            if "wi-fi" in alias_lower or "ethernet" in alias_lower:
                score += 15

            results.append({
                "alias": alias,
                "ip": ip,
                "status": status_str,
                "is_virtual": is_virtual,
                "score": score
            })

    # Sort best candidates first
    results.sort(key=lambda x: x["score"], reverse=True)
    if not results:
        results.append({
            "alias": "Loopback",
            "ip": "127.0.0.1",
            "status": "Up",
            "is_virtual": False,
            "score": 0
        })
    return results

def get_primary_lan_ip():
    """
    Renvoie la meilleure adresse IP pour la connexion avec le téléphone.
    """
    interfaces = get_network_interfaces()
    physical = [i for i in interfaces if not i["is_virtual"] and i["status"] == "Up"]
    if physical:
        return physical[0]["ip"]
    return interfaces[0]["ip"]
