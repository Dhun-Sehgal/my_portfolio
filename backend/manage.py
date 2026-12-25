import getpass
import sys

from app import create_app
from app.db import set_owner


def owner():
    _, make_session = create_app().extensions["db"]
    email = input("Email you'll log in with: ").strip()
    if "@" not in email:
        sys.exit("Enter a full email address.")
    password = getpass.getpass("Password (at least 12 characters): ")
    if password != getpass.getpass("Type it again: "):
        sys.exit("The passwords don't match. Nothing was saved.")
    try:
        with make_session() as db:
            set_owner(db, email, password)
    except ValueError as e:
        sys.exit(str(e))
    print("Saved. Log in at /admin")


def run():
    create_app().run(host="127.0.0.1", port=5000)


if __name__ == "__main__":
    command = {"owner": owner, "run": run}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    command() if command else print(__doc__)
