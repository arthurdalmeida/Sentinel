from datetime import datetime
import ipaddress
import re

SSH_PATTERN = re.compile(
    r"(?:"
    r"(?P<timestamp>[A-Za-z]{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})"
    r"\s+(?P<hostname>\S+)"
    r"\s+sshd\[(?P<pid>\d+)\]:\s+"
    r")?"
    r"(?P<status>Accepted|Failed) password for "
    r"(?:invalid user )?(?P<username>\w+) from "
    r"(?P<source_ip>\S+) "
    r"port (?P<port>\d+)"
    r"(?:\s+ssh2)?"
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


def normalize_timestamp(timestamp: str, year: int) -> str | None:
    timestamp = f"{year} {timestamp}"

    try:
        date = datetime.strptime(timestamp, "%Y %b %d %H:%M:%S")
        data = date.isoformat()
        return data

    except ValueError:
        return None


def parse_log(log: str, year: int | None = None) -> dict | None:
    result = SSH_PATTERN.fullmatch(log)

    if result:
            data = result.groupdict()
            data["port"] = int(data["port"])

            if data["pid"] is not None:
                data["pid"] = int(data["pid"])

            if data["timestamp"] is not None:
                if year is None:
                    return None
                
                data["timestamp"] = normalize_timestamp(data["timestamp"], year)

                if data["timestamp"] is None:
                    return None

            if is_valid_ip(data["source_ip"]) and is_valid_port(data["port"]):
                 data["status"] = STATUS_MAP[data["status"]]
                 return data

    return None