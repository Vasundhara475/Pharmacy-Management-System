import bcrypt

def hash_password(password):
    """Hash a password using bcrypt"""
    if isinstance(password, str):
        password = password.encode('utf-8')
    return bcrypt.hashpw(password, bcrypt.gensalt())

def verify_password(password, hashed):
    """Verify a password against its hash"""
    # Convert password to bytes if it's a string
    if isinstance(password, str):
        password = password.encode('utf-8')
    
    # Convert hashed password to bytes if it's a string
    if isinstance(hashed, str):
        hashed = hashed.encode('utf-8')
    
    # bcrypt.checkpw handles the comparison
    return bcrypt.checkpw(password, hashed)
