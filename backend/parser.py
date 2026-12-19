import ipaddress
import re

SSH_PATTERN = re.compile(
    r"(?P<status>Accepted|Failed) password for "
    r"(?:invalid user )?(?P<username>\w+) from "
    r"(?P<source_ip>\S+) "
    r"port (?P<port>\d+)"
)

STATUS_MAP = {
    "Accepted": "successful_login",
    "Failed": "failed_login"
}

def is_valid_ip(ip: str) -> bool:
    try:
        ipaddress.ip_address(ip)
        return True
    
    except ValueError:
        return False


def is_valid_port(port: int) -> bool:
    return 1 <= port <= 65535


def parse_log(log: str) -> dict | None:
    result = SSH_PATTERN.search(log)

    if result:
            data = result.groupdict()
            data["port"] = int(data["port"])

            if is_valid_ip(data["source_ip"]) and is_valid_port(data["port"]):
                 data["status"] = STATUS_MAP[data["status"]]
                 return data

    return None