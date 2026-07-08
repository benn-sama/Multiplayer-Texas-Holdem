import os
from dotenv import load_dotenv

load_dotenv()

# loads SECRET via .env file
SECRET_KEY = os.getenv("SECRET_KEY")

# from string -> bytes
SECRET_KEY_BYTES = SECRET_KEY.encode() if SECRET_KEY else None


# returns secret key
# use this function ALWAYS when retrieving SECRET_KEY from .env
def get_secret(SECRET_KEY):
    # exception if secret key is not found
    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY missing...")

    return SECRET_KEY
