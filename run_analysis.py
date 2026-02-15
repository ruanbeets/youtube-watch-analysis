import sys
import time
from core.engine import analyze


WIDTH = 70


def banner():
    print("\n" + "=" * WIDTH)
    print("        YOUTUBE BEHAVIORAL INTELLIGENCE ENGINE v2")
    print("=" * WIDTH + "\n")


def section(title):
    print("\n" + "-" * WIDTH)
    print(f"[ {title} ]")
    print("-" * WIDTH)


def print_kv_block(data, indent=3):
    for k, v in data.items():
        print(" " * indent + f"{k:<25}: {v}")


def print_top_channels(channels, limit=10):
    sorted_channels = sorted(
        channels.items(),
        key=lambda x: x[1]["total_watches"],
        reverse=True,
    )

    for i, (channel, data) in enumerate(sorted_channels[:limit], start=1):
        print(f"{i:>2}. {channel:<35} {data['total_watches']:>8} watches")


def main():
    if len(sys.argv) < 2:
        print("Usage: python run_analysis.py path/to/history.json")
        return

    path = sys.argv[1]

    banner()

    print("Starting analysis...\n")
    start_time = time.time()

    results = analyze(path)

    elapsed = round(time.time() - start_time, 2)

    # ==============================
    # GLOBAL SUMMARY
    # ==============================
    section("GLOBAL SUMMARY")

    print_kv_block(results["global"])

    print(f"\nProcessing Time: {elapsed} seconds")

    # ==============================
    # YOUTUBE (NON-MUSIC)
    # ==============================
    section("YOUTUBE — VIDEO BEHAVIOR")

    yt = results["youtube"]

    print("\n>> CORE")
    print_kv_block(yt["core"])

    print("\n>> RECENCY")
    print_kv_block(yt["recency"])

    print("\n>> TIME PATTERNS")
    print_kv_block(yt["time_patterns"])

    print("\n>> CONCENTRATION")
    print_kv_block(yt["concentration"])

    print("\n>> ENTROPY")
    print_kv_block(yt["entropy"])

    print("\n>> BINGE METRICS")
    print_kv_block(yt["binge"])

    print("\n>> TOP CHANNELS")
    print_top_channels(yt["channels"])

    # ==============================
    # YOUTUBE MUSIC
    # ==============================
    section("YOUTUBE MUSIC — AUDIO BEHAVIOR")

    music = results["music"]

    print("\n>> CORE")
    print_kv_block(music["core"])

    print("\n>> RECENCY")
    print_kv_block(music["recency"])

    print("\n>> TIME PATTERNS")
    print_kv_block(music["time_patterns"])

    print("\n>> GENRE SPREAD")
    print_kv_block(music["genre"])

    print("\n>> CONCENTRATION")
    print_kv_block(music["concentration"])

    print("\n>> TOP ARTISTS")
    print_top_channels(music["channels"])

    # ==============================
    # BEHAVIORAL PROFILE
    # ==============================
    section("BEHAVIORAL PROFILE SUMMARY")

    profile = results["behavioral_profile"]

    print_kv_block(profile)

    print("\n" + "=" * WIDTH)
    print("ANALYSIS COMPLETE")
    print("=" * WIDTH + "\n")


if __name__ == "__main__":
    main()
