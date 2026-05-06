from __future__ import annotations

import sys


def main() -> int:
    try:
        from bubble_simulation.app import BubbleSimulationApp
    except ImportError as exc:
        print(
            "Dependensi belum lengkap. Instal dulu dengan:\n"
            "pip install -r requirements.txt\n\n"
            f"Detail error: {exc}"
        )
        return 1

    app = BubbleSimulationApp()
    return app.run()


if __name__ == "__main__":
    raise SystemExit(main())

