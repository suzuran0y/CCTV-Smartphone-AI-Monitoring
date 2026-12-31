"""Issue an administrator token only in the operator's separate Compose exec session."""
import argparse
from pathlib import Path

from app.core.auth import AuthStore


def main(data_dir=Path("/data")):
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="Replace the token and revoke browser sessions")
    args = parser.parse_args()
    database = data_dir / "app/config/auth.sqlite3"
    if not database.is_file():
        parser.error("Wait for Sentinel to start and check the /data mount.")
    token = AuthStore(database).initialize(reset=args.reset)
    if token is None:
        parser.error("Administrator already configured. Use --reset only to replace a lost token.")
    print("Administrator token (shown once; store securely): " + token)


if __name__ == "__main__":
    main()
