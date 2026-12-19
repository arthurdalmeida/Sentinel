from backend.pipeline import process_logs, generate_statistics

def test_generate_statistics():
    events = [
        {"status": "successful_login"},
        {"status": "failed_login"},
        {"status": "failed_login"}
    ]

    rejected_logs = ["Invalid log"]

    expected = {
        "total_logs": 4,
        "valid_events": 3,
        "rejected_count": 1,
        "successful_logins": 1,
        "failed_logins": 2,
        "parse_rate": 75.0
    }

    assert generate_statistics(events, rejected_logs) == expected



def test_empty_statistics():
    events = []
    rejected_logs = []

    expected = {
        "total_logs": 0,
        "valid_events": 0,
        "rejected_count": 0,
        "successful_logins": 0,
        "failed_logins": 0,
        "parse_rate": 0.0
    }

    assert generate_statistics(events, rejected_logs) == expected



def test_all_valid_events():
    events = [
        {"status": "successful_login"},
        {"status": "successful_login"},
    ]

    rejected_logs = []

    expected = {
        "total_logs": 2,
        "valid_events": 2,
        "rejected_count": 0,
        "successful_logins": 2,
        "failed_logins": 0,
        "parse_rate": 100.0
    }

    assert generate_statistics(events, rejected_logs) == expected



def test_all_rejected_statistics():
    events = []

    rejected_logs = [
        "Invalid log",
        "Invalid log"
    ]

    expected = {
        "total_logs": 2,
        "valid_events": 0,
        "rejected_count": 2,
        "successful_logins": 0,
        "failed_logins": 0,
        "parse_rate": 0.0
    }

    assert generate_statistics(events, rejected_logs) == expected



def test_process_logs(tmp_path):
    file_path = tmp_path / "test.log"

    file_path.write_text(
        "Accepted password for root from 10.0.0.25 port 443\n"
        "Failed password for admin from 192.168.1.10 port 22\n"
        "Invalid log\n",
        encoding="utf-8"
    )

    result = process_logs(str(file_path), 2026)

    assert len(result["events"]) == 2
    assert result["rejected_logs"] == ["Invalid log"]

    assert result["statistics"] == {
        "total_logs": 3,
        "valid_events": 2,
        "rejected_count": 1,
        "successful_logins": 1,
        "failed_logins": 1,
        "parse_rate": 66.67
    }



def test_process_empty_file(tmp_path):
    file_path = tmp_path / "test.log"

    file_path.write_text(
        "",
        encoding="utf-8"
    )

    result = process_logs(str(file_path), 2026)

    assert len(result["events"]) == 0
    assert result["rejected_logs"] == []

    assert result["statistics"] == {
        "total_logs": 0,
        "valid_events": 0,
        "rejected_count": 0,
        "successful_logins": 0,
        "failed_logins": 0,
        "parse_rate": 0.0
    }



def test_all_valid_logs(tmp_path):
    file_path = tmp_path / "test.log"

    file_path.write_text(
        "Accepted password for root from 10.0.0.25 port 443\n"
        "Failed password for admin from 192.168.1.10 port 22\n",
        encoding="utf-8"
    )

    result = process_logs(str(file_path), 2026)

    assert len(result["events"]) == 2
    assert result["rejected_logs"] == []

    assert result["statistics"] == {
        "total_logs": 2,
        "valid_events": 2,
        "rejected_count": 0,
        "successful_logins": 1,
        "failed_logins": 1,
        "parse_rate": 100.00
    }



def test_all_invalid_logs(tmp_path):
    file_path = tmp_path / "test.log"

    file_path.write_text(
        "Invalid log\n"
        "Invalid log\n",
        encoding="utf-8"
    )

    result = process_logs(str(file_path), 2026)

    assert result["events"] == []
    assert result["rejected_logs"] == ["Invalid log", "Invalid log"]

    assert result["statistics"] == {
        "total_logs": 2,
        "valid_events": 0,
        "rejected_count": 2,
        "successful_logins": 0,
        "failed_logins": 0,
        "parse_rate": 0.0
    }



def test_process_logs_with_metadata(tmp_path):
    file_path = tmp_path / "test.log"

    file_path.write_text(
        "Dec 19 12:30:45 server sshd[2048]: Failed password for admin from 192.168.1.10 port 22 ssh2\n",
        encoding="utf-8"
    )

    result = process_logs(str(file_path), 2026)

    assert len(result["events"]) == 1
    assert result["rejected_logs"] == []

    assert result["events"][0]["timestamp"] == "2026-12-19T12:30:45"
    assert result["events"][0]["hostname"] == "server"
    assert result["events"][0]["pid"] == 2048

    assert result["statistics"] == {
        "total_logs": 1,
        "valid_events": 1,
        "rejected_count": 0,
        "successful_logins": 0,
        "failed_logins": 1,
        "parse_rate": 100.0
    }