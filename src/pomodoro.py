import time
import argparse
import sys
import select
import subprocess

def format_time(seconds: int) -> str:
    minutes = seconds // 60
    seconds = seconds % 60
    return f"{minutes:02d}:{seconds:02d}"

def notify_mac(title: str, message: str) -> None:
    """
    Show a macOS notification via AppleScript (osascript).
    If not on macOS / blocked, it fails silently.
    """
    safe_title = title.replace('"', '\\"')
    safe_message = message.replace('"', '\\"')
    script = f'display notification "{safe_message}" with title "{safe_title}"'
    try:
        subprocess.run(["osascript", "-e", script], check=False)
    except FileNotFoundError:
        pass

def play_sound_mac() -> None:
    """
    Plays a system sound on macOS (optional).
    """
    try:
        subprocess.run(["afplay", "/System/Library/Sounds/Glass.aiff"], check=False)
    except FileNotFoundError:
        pass

def read_command_nonblocking() -> "str | None":
    """
    Reads a line from stdin if available (non-blocking).
    Returns the command (lowercase) or None if nothing was typed.
    Commands are expected like: q, p, s, h (then Enter).
    """
    if select.select([sys.stdin], [], [], 0)[0]:
        return sys.stdin.readline().strip().lower()
    return None

def print_help_controls() -> None:
    print(
        "\nControls:\n"
        "  q + Enter  = quit\n"
        "  p + Enter  = pause/resume\n"
        "  s + Enter  = skip current phase\n"
        "  h + Enter  = show this help\n"
    )

def countdown(duration_seconds: int, label: str) -> tuple[bool, bool]:
    """
    Runs a countdown.
    Returns (completed, quit_all):
      - completed=True  -> reached 0 normally
      - completed=False -> user skipped or paused-quit etc.
      - quit_all=True   -> user asked to quit the whole program
    """
    print_help_controls()
    paused = False

    try:
        remaining = duration_seconds
        while remaining >= 0:
            cmd = read_command_nonblocking()
            if cmd == "q":
                print("\n🛑 Programm beendet (q).")
                return (False, True)

            if cmd == "h":
                print_help_controls()

            if cmd == "s":
                print("\n⏭️ Phase übersprungen (s).")
                return (False, False)

            if cmd == "p":
                paused = not paused
                if paused:
                    print("\n⏸️ Pausiert (p).")
                else:
                    print("▶️ Weiter (p).")

            status = "PAUSE" if paused else label
            sys.stdout.write(f"\r{status} {format_time(remaining)} ")
            sys.stdout.flush()

            time.sleep(1)

            if not paused:
                remaining -= 1

        print("\n⏰ Fertig!\a")
        return (True, False)

    except KeyboardInterrupt:
        print("\n⏸️ Abgebrochen (CTRL+C).")
        return (False, True)

def main():
    parser = argparse.ArgumentParser(description="Pomodoro CLI Timer")
    parser.add_argument("--work", type=int, default=25, help="Work time in minutes")
    parser.add_argument("--breaktime", type=int, default=5, help="Break time in minutes")
    parser.add_argument("--longbreak", type=int, default=15, help="Long break time in minutes")
    parser.add_argument("--longbreak-every", type=int, default=4, help="Long break every N pomodoros")
    parser.add_argument("--cycles", type=int, default=1, help="Number of cycles")
    parser.add_argument("--sound", action="store_true", help="Play macOS sound on notifications")
    args = parser.parse_args()

    notify_mac("🍅 Pomodoro Test", "Wenn du das siehst, funktioniert notify_mac")
    if args.sound:
        play_sound_mac()


    for cycle in range(1, args.cycles + 1):
        print(f"\n🍅 Pomodoro {cycle}/{args.cycles}")

        # Work phase
        completed, quit_all = countdown(args.work * 60, "Focus:")
        if quit_all:
            break

        if completed:
            notify_mac("🍅 Pomodoro", "Focus fertig! Jetzt ist Pause.")
            if args.sound:
                play_sound_mac()

        is_long_break = args.longbreak_every > 0 and cycle % args.longbreak_every == 0
        break_minutes = args.longbreak if is_long_break else args.breaktime
        break_label = "Long Break:" if is_long_break else "Break:"

        # Break phase
        completed, quit_all = countdown(break_minutes * 60, break_label)
        if quit_all:
            break

        if completed:
            if is_long_break:
                notify_mac("🍅 Pomodoro", "Long Break vorbei! Weiter geht's mit Focus.")
            else:
                notify_mac("🍅 Pomodoro", "Pause vorbei! Weiter geht's mit Focus.")
            if args.sound:
                play_sound_mac()

    print("\n👋 Programm beendet.")

if __name__ == "__main__":
    main()

# Normal Benutzen: python3 src/pomodoro.py --work 25 --breaktime 5 --cycles 2
# Mit Sound bei Notifications: python3 src/pomodoro.py --sound
