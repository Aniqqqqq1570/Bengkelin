from werkzeug.security import generate_password_hash, check_password_hash

def hash_password(password):
    """Mengubah password menjadi hash."""
    if not password:
        raise ValueError("Password tidak boleh kosong.")

    return generate_password_hash(password)


def verify_password(hashed_password, password):
    """Memeriksa kecocokan password dengan hash."""
    if not hashed_password or not password:
        return False

    return check_password_hash(hashed_password, password)
