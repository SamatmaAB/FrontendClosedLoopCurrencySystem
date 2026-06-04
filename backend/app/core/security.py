import bcrypt

def get_password_hash(password: str) -> str:
    """
    Takes a plain-text password and returns a scrambled bcrypt hash.
    """
    # bcrypt requires bytes, so we encode the string to utf-8 first
    password_bytes = password.encode('utf-8')
    
    # Generate a secure mathematical salt and hash the password
    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(password_bytes, salt)
    
    # Decode it back to a normal string so we can save it in PostgreSQL
    return hashed_bytes.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Takes a plain-text password, hashes it, and compares it to the hash in the DB.
    Returns True if they match mathematically, False if they don't.
    """
    password_bytes = plain_password.encode('utf-8')
    hash_bytes = hashed_password.encode('utf-8')
    
    return bcrypt.checkpw(password_bytes, hash_bytes)