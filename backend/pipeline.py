from backend.reader import read_logs
from backend.parser import parse_log


def process_logs(file_path: str, year: int | None = None) -> dict:
    logs = read_logs(file_path)

    events = []
    rejected_logs = []

    for log in logs:
        result = parse_log(log, year)

        if result is None:
            rejected_logs.append(log)
        else:
            events.append(result)

    statistics = generate_statistics(events, rejected_logs)

    return {
        "events": events,
        "rejected_logs": rejected_logs,
        "statistics": statistics
    }



def generate_statistics(events: list[dict], rejected_logs: list[str]) -> dict:
    valid_events = len(events)
    rejected_count = len(rejected_logs)
    total_logs = valid_events + rejected_count

    successful_logins = 0
    failed_logins = 0

    for event in events:
        if event["status"] == "successful_login":
            successful_logins += 1

        elif event["status"] == "failed_login":
            failed_logins += 1

    if total_logs > 0:
        parse_rate = round((valid_events / total_logs) * 100, 2)
    else:
        parse_rate = 0.0

    return {
        "total_logs": total_logs,
        "valid_events": valid_events,
        "rejected_count": rejected_count,
        "successful_logins": successful_logins,
        "failed_logins": failed_logins,
        "parse_rate": parse_rate  
    }