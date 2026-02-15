from datetime import timedelta


def build_sessions(events, gap_minutes=30):
    if not events:
        return []

    events = sorted(events, key=lambda x: x.watched_at)

    sessions = []
    current_session = [events[0]]

    for prev, curr in zip(events, events[1:]):
        if curr.watched_at - prev.watched_at <= timedelta(minutes=gap_minutes):
            current_session.append(curr)
        else:
            sessions.append(current_session)
            current_session = [curr]

    sessions.append(current_session)

    return sessions
