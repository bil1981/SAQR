from pathlib import Path

import uvicorn

CERT_DIR = Path(__file__).resolve().parent / 'certs'
SSL_CERTFILE = CERT_DIR / 'cert.pem'
SSL_KEYFILE = CERT_DIR / 'key.pem'

if __name__ == '__main__':
    uvicorn.run(
        'main_fastapi:app',
        host='0.0.0.0',
        port=5000,
        reload=True,
        ssl_certfile=str(SSL_CERTFILE),
        ssl_keyfile=str(SSL_KEYFILE),
    )
