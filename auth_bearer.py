# auth_bearer.py

from jose import jwt, JWTError
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer

# Import what you need to talk to the database
from database import SessionLocal
from models import TokenTable, Student

# Use the same secret key and algorithm from your utils.py
from utils import JWT_SECRET_KEY, ALGORITHM


class JWTBearer(HTTPBearer):
    async def __call__(self, request: Request):
        credentials = await super().__call__(request)
        db = SessionLocal()
        try:
            if not credentials or not credentials.scheme == "Bearer":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Invalid authentication scheme.",
                )

            # 1. Cryptographically decode the token using JOSE
            try:
                payload = jwt.decode(
                    credentials.credentials, JWT_SECRET_KEY, algorithms=[ALGORITHM]
                )
                user_usn = payload.get("sub")
                if user_usn is None:
                    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid token payload.")
            except JWTError:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Invalid token or expired token.",
                )

            # 2. Check if the token is active in the database
            token_record = db.query(TokenTable).filter(
                TokenTable.usn == user_usn,
                TokenTable.access_token == credentials.credentials,
                TokenTable.status == True
            ).first()

            if not token_record:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Token has been blocked or logged out."
                )

            #attach the user to the request 
            request.state.user = db.query(Student).filter(Student.usn == user_usn).first()

            return credentials.credentials

        finally:
            db.close()