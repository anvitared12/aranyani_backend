import os
import httpx
from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError

AUTH0_DOMAIN   = os.getenv("AUTH0_DOMAIN")    # e.g. dev-xxxx.us.auth0.com
AUTH0_AUDIENCE = os.getenv("AUTH0_AUDIENCE")  # e.g. https://aranyani.api

bearer_scheme = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme)
) -> str:
    token = credentials.credentials
    try:
        # Fetch Auth0 public keys
        jwks_url = f"https://{AUTH0_DOMAIN}/.well-known/jwks.json"
        jwks = httpx.get(jwks_url).json()

        unverified_header = jwt.get_unverified_header(token)
        rsa_key = next(
            {
                "kty": k["kty"], "kid": k["kid"],
                "use": k["use"], "n": k["n"], "e": k["e"]
            }
            for k in jwks["keys"]
            if k["kid"] == unverified_header["kid"]
        )
        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=["RS256"],
            audience=AUTH0_AUDIENCE,
            issuer=f"https://{AUTH0_DOMAIN}/"
        )
        return payload["sub"]  # Auth0 user ID e.g. "auth0|abc123"
    except (JWTError, StopIteration, Exception) as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")