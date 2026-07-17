import bcrypt


def hash_password(plain_password: str) -> str:
    """
    Turns a plaintext password into a bcrypt hash. bcrypt automatically
    generates and embeds a random "salt" into the hash itself - this is
    why hashing the SAME password twice produces two DIFFERENT hashes.
    That matters: without a random salt, two users with the same password
    would have identical hashes, which leaks information (an attacker
    could tell they share a password) and makes precomputed "rainbow
    table" attacks much easier.
    """
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Checks a login attempt's password against the stored hash. Note this
    never "decrypts" the hash - hashing is one-way. Instead it re-hashes
    the attempt using the SAME salt (which is stored inside the hash
    string itself) and checks if the result matches.
    """
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )
