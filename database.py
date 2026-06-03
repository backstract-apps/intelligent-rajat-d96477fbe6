

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-40fb705ec3024cc38d3386965a27d95e-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA0ODc0NTAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU4ZDUyLTY3MDEtNzAyMy04NDUwLTcwYWM2YTg5NTBlOSJdfSwicnciOnsibnMiOlsiMDE5ZThkNTItNjcwMS03MDIzLTg0NTAtNzBhYzZhODk1MGU5Il19fSwicmlkIjoiZDVlMjM0ZjktNTlkMy00MjNlLWFiM2MtOGEzMGYxNDFlOTg4In0.ST3d6-6MSBW67ptGxCLsieeNsS5nCFyQYLD0UG8uZJdNxkuOJlckjA9pOoB-qrEjRZqq2UpIoMSLk7PZjGCHDA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

