from bot import (
    get_client,
    follow_user,
    unfollow_user,
    upload_photo,
    send_message,
    print_followers,
    print_following,
)


def main():
    cl = get_client()

    while True:
        print("\n--- Instagram Automation Bot ---")
        print("1. Follow a user")
        print("2. Unfollow a user")
        print("3. Upload a photo")
        print("4. Send a direct message")
        print("5. View followers")
        print("6. View following")
        print("7. Exit")

        choice = input("Choose an option (1-7): ").strip()

        try:
            if choice == "1":
                target = input("Username to follow: ").strip()
                follow_user(cl, target)

            elif choice == "2":
                target = input("Username to unfollow: ").strip()
                unfollow_user(cl, target)

            elif choice == "3":
                path = input("Path to .jpg image (e.g., sample.jpg): ").strip()
                caption = input("Caption: ").strip()
                upload_photo(cl, path, caption)

            elif choice == "4":
                raw_users = input("Recipient usernames (comma-separated): ")
                users = [u.strip() for u in raw_users.split(",") if u.strip()]
                text = input("Message: ").strip()
                send_message(cl, text, users)

            elif choice == "5":
                target = input("Username to check followers: ").strip()
                print_followers(cl, target, limit=10)

            elif choice == "6":
                target = input("Username to check following: ").strip()
                print_following(cl, target, limit=10)

            elif choice == "7":
                print("Goodbye!")
                break

            else:
                print("Invalid choice. Please enter a number from 1 to 7.")

        except Exception as e:
            print(f"Action failed: {e}")


if __name__ == "__main__":
    main()