import base64
from loguru import logger
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.padding import PKCS7


def decrypt_api_key(encrypted_key: str, iv: str, password: str) -> str | None:
    logger.info("Decrypting API key")
    try:
        key = password.encode("utf-8")
        iv_bytes = iv.encode("utf-8")
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv_bytes))
        decryptor = cipher.decryptor()
        decrypted = decryptor.update(base64.b64decode(encrypted_key)) + decryptor.finalize()
        unpadder = PKCS7(128).unpadder()
        result = (unpadder.update(decrypted) + unpadder.finalize()).decode("utf-8")
        logger.info("API key decrypted successfully")
        return result
    except Exception as e:
        logger.error(f"Error decrypting API key: {e}")
        return None
