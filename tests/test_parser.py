import pytest

from backend.parser import (
    is_valid_port,
    is_valid_ip,
    normalize_timestamp,
    parse_log
)


@pytest.mark.parametrize("port, expected", [
    (1, True),
    (65535, True),
    (0, False),
    (65536, False)
])


def test_is_valid_port(port, expected):
    assert is_valid_port(port) == expected


@pytest.mark.parametrize("ip, expected", [
    ("192.168.1.10", True),
    ("2001:db8::1", True),
    ("999.168.1.10", False)
])


def test_is_valid_ip(ip, expected):
    assert is_valid_ip(ip) == expected


@pytest.mark.parametrize("timestamp, year, expected", [
    ("Dec 19 12:30:45", 2026, "2026-12-19T12:30:45"),
    ("Feb 30 12:00:00", 2026, None),
    ("Feb 29 08:00:00", 2028, "2028-02-29T08:00:00"),
    ("Feb 29 08:00:00", 2026, None),
    ("Dec 19 25:00:00", 2026, None)
])

def test_normalize_timestamp(timestamp, year, expected):
    assert normalize_timestamp(timestamp, year) == expected



def test_parse_successful_login():
    log = "Accepted password for root from 10.0.0.25 port 443"

    expected = {
        "timestamp": None,
        "hostname": None,
        "pid": None,
        "status": "successful_login",
        "username": "root",
        "source_ip": "10.0.0.25",
        "port": 443
    }

    assert parse_log(log) == expected


def test_parse_failed_login():
    log = "Failed password for admin from 192.168.1.10 port 22"

    expected = {
        "timestamp": None,
        "hostname": None,
        "pid": None,
        "status": "failed_login",
        "username": "admin",
        "source_ip": "192.168.1.10",
        "port": 22
    }

    assert parse_log(log) == expected



def test_parse_full_log():
    log = "Dec 19 12:30:45 server sshd[2048]: Failed password for invalid user guest from 2001:db8::1 port 54321 ssh2"

    expected = {
        "timestamp": "2026-12-19T12:30:45",
        "hostname": "server",
        "pid": 2048,
        "status": "failed_login",
        "username": "guest",
        "source_ip": "2001:db8::1",
        "port": 54321
    }

    assert parse_log(log, 2026) == expected



@pytest.mark.parametrize("log, year", [
    ("Failed password for admin from 999.168.1.10 port 22", 2026),

    ("Failed password for admin from 192.168.1.10 port 99999", 2026),

    ("Feb 30 12:30:45 server sshd[2048]: Failed password for admin from 192.168.1.10 port 22", 2026),

    ("Invalid log", 2026),

    ("INVALID HEADER Failed password for admin from 192.168.1.10 port 22", 2026),

    ("Failed password for admin from 192.168.1.10 port 22abc", 2026),

    ("Dec 19 12:30:45 server sshd[2048]: Failed password for admin from 192.168.1.10 port 22", None)
])


def test_parse_invalid_log(log, year):
    assert parse_log(log, year) is None