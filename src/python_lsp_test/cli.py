"""Interface CLI pour le client HTTP."""
import argparse
import sys


def main() -> None:
    """Point d'entrée CLI principal."""
    parser = argparse.ArgumentParser(
        prog="http-test",
        description="Client HTTP avec retry automatique et logging.",
    )
    parser.add_argument("url", help="URL cible")
    parser.add_argument("--method", default="GET", choices=["GET", "POST", "PUT", "DELETE"])
    parser.add_argument("--retries", type=int, default=3, help="Nombre de retries max")
    parser.add_argument("--verbose", action="store_true", help="Mode verbeux")

    args = parser.parse_args()
    print(f"🚀 HTTP Client v0.1.0 — {args.method} {args.url}")


if __name__ == "__main__":
    main()
