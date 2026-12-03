
from getpass import getpass

from database import SessionLocal
from models import User
from security import hash_password, verify_password


# Accounts to recover
accounts = {
    9: {
        "email": "admin@aiproject.com",
        "role": "admin"
    },
    7: {
        "email": "chakri8848@gmail.com",
        "role": "manager"
    },
    11: {
        "email": "newemployee@test.com",
        "role": "employee"
    }
}


def main():
    db = SessionLocal()

    try:
        # Verify that the selected accounts exist
        users = {}

        for user_id, expected in accounts.items():
            user = db.query(User).filter(
                User.id == user_id
            ).first()

            if user is None:
                raise ValueError(
                    f"Account ID {user_id} was not found."
                )

            if (
                user.email != expected["email"]
                or user.role != expected["role"]
            ):
                raise ValueError(
                    f"Account verification failed for ID {user_id}."
                )

            users[user_id] = user

        print("All three accounts verified.")

        # Collect new passwords privately
        new_passwords = {}

        for user_id, user in users.items():
            print(f"\nSet new password for: {user.email}")

            password = getpass("Enter new password: ")
            confirm = getpass("Confirm new password: ")

            if not password:
                raise ValueError("Password cannot be empty.")

            if password != confirm:
                raise ValueError("Passwords do not match.")

            new_passwords[user_id] = password

        # Hash and update only password_hash
        for user_id, password in new_passwords.items():
            users[user_id].password_hash = hash_password(password)

            if not verify_password(
                password,
                users[user_id].password_hash
            ):
                raise ValueError(
                    f"Password verification failed for ID {user_id}."
                )

        db.commit()

        print("\nPassword recovery successful!")
        print("Admin ID 9: Updated")
        print("Manager ID 7: Updated")
        print("Employee ID 11: Updated")

    except Exception as error:
        db.rollback()
        print("\nRecovery failed:", error)

    finally:
        db.close()


if __name__ == "__main__":
    main()
