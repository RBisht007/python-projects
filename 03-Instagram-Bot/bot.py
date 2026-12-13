import os
from pathlib import Path
from dotenv import load_dotenv
from instagrapi import Client

load_dotenv()   #  i added this line to load environment variables from a .env file

SESSION_FILE = Path("session.json")  #File to store session data 

def get_client() -> Client:
    """Log in to Instagram using session ID or saved session."""
    username = os.getenv("IG_USERNAME")
    password = os.getenv("IG_PASSWORD")
    session_id = os.getenv("IG_SESSIONID")

    cl = Client()

    if SESSION_FILE.exists():
        cl.load_settings(SESSION_FILE)

    if session_id:
        cl.login_by_sessionid(session_id)
        cl.dump_settings(SESSION_FILE)
        print("Logged in successfully using session ID")
        return cl

    if not username or not password:
        raise ValueError("Set IG_SESSIONID (or IG_USERNAME and IG_PASSWORD) in your .env file.")

    cl.login(username, password)
    cl.dump_settings(SESSION_FILE)
    print(f"Logged in successfully as {username}")
    return cl


def follow_user(cl: Client, username: str) -> None:
    user_id = cl.user_id_from_username(username)
    cl.user_follow(user_id)
    print(f"Followed: {username}")

def unfollow_user(cl: Client, username: str) -> None:
    user_id = cl.user_id_from_username(username)
    cl.user_unfollow(user_id)
    print(f"Unfollowed: {username}")


def upload_photo(cl: Client, image_path: str, caption: str) -> None:
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path}")
    media = cl.photo_upload(path, caption=caption)
    print(f"Uploaded photo! Post code: {media.code}")


def send_message(cl: Client, text: str, usernames: list[str]) -> None:
    user_ids = [cl.user_id_from_username(name) for name in usernames]
    cl.direct_send(text, user_ids=user_ids)
    print(f"Message sent to: {', '.join(usernames)}")


def print_followers(cl: Client, username: str, limit: int = 10) -> None:
    user_id = cl.user_id_from_username(username)
    followers = cl.user_followers(user_id, amount=limit)
    print(f"\nShowing up to {limit} followers of {username}:")
    for user in followers.values():
        print(f"- {user.username} ({user.full_name})")


def print_following(cl: Client, username: str, limit: int = 10) -> None:
    user_id = cl.user_id_from_username(username)
    following = cl.user_following(user_id, amount=limit)
    print(f"\nShowing up to {limit} accounts {username} is following:")
    for user in following.values(): 
        print(f"- {user.username} ({user.full_name})")