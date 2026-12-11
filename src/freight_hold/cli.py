import argparse
from .db import connect
from .security import hash_password

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create-user")
    create.add_argument("--username", required=True)
    create.add_argument("--password", required=True)
    create.add_argument("--role", choices=["admin","operations","supervisor"], required=True)
    args = parser.parse_args()
    if args.command == "create-user":
        with connect() as db:
            db.execute("INSERT INTO users(username,password_hash,role) VALUES(?,?,?)",
                       (args.username, hash_password(args.password), args.role))
            db.commit()
        print("User created.")
if __name__ == "__main__":
    main()
