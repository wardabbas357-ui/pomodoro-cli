import time
import argparse
import sys
import select

def format_time(seconds):
    minutes = seconds // 60
    seconds = seconds % 60
    return f"{minutes:02d}:{seconds:02d}"

def user_requested_quit():
    """Check if user typed 'q' + Enter"""
    if select.select([sys.stdin], [], [], 0)[0]:
        user_input = sys.stdin.readline().strip().lower()
        if user_input == "q":
            return True
    return False

def countdown(duration, label):
    print("👉 Tippe 'q' + Enter zum Stoppen")
    try:
        for remaining in range(duration, -1, -1):
            if user_requested_quit():
                print("\n🛑 Timer manuell gestoppt.")
                return False

            sys.stdout.write(f"\r{label} {format_time(remaining)} ")
            sys.stdout.flush()
            time.sleep(1)

        print("\n⏰ Fertig!\a")
        return True

    except KeyboardInterrupt:
        print("\n⏸️ Abgebrochen.")
        return False

def main():
    parser = argparse.ArgumentParser(description="Pomodoro CLI Timer")
    parser.add_argument("--work", type=int, default=25, help="Work time in minutes")
    parser.add_argument("--breaktime", type=int, default=5, help="Break time in minutes")
    parser.add_argument("--cycles", type=int, default=1, help="Number of cycles")
    args = parser.parse_args()

    for cycle in range(1, args.cycles + 1):
        print(f"\n🍅 Pomodoro {cycle}/{args.cycles}")

        if not countdown(args.work * 60, "Focus:"):
            break

        if not countdown(args.breaktime * 60, "Break:"):
            break

    print("\n👋 Programm beendet.")

if __name__ == "__main__":
    main()
