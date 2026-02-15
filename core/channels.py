from collections import defaultdict


def channel_stats(events):
    stats = defaultdict(list)

    for e in events:
        stats[e.channel].append(e.watched_at)

    results = {}

    for channel, times in stats.items():
        times.sort()

        results[channel] = {
            "total_watches": len(times),
            "first_watch": times[0],
            "last_watch": times[-1],
        }

    return results
