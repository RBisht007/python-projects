import re


def validate_email(email):

    # Step 1: Remove extra spaces
    email = email.strip()

    # Step 2: Check email length
    if len(email) > 254:
        return False

    # Step 3: Check exactly one @ symbol
    if email.count("@") != 1:
        return False

    # Step 4: Separate username and domain
    username, domain = email.split("@")

    # Step 5: Check username and domain
    if username == "" or domain == "":
        return False

    if len(username) > 64:
        return False

    # Step 6: Check consecutive dots
    if ".." in email:
        return False

    # Step 7: Regular Expression
    pattern = r"^[A-Za-z0-9_%+-]+(?:\.[A-Za-z0-9_%+-]+)*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$"

    if not re.fullmatch(pattern, email):
        return False

    # Step 8: Check domain parts
    domain_parts = domain.split(".")

    for part in domain_parts:

        if part == "":
            return False

        if part.startswith("-") or part.endswith("-"):
            return False

    # All conditions passed
    return True