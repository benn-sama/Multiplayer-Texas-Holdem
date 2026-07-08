import uvicorn
from engine import engine
from base import Base

from app import app, fastapi_app
from routes import auth_router, user_router
from routes.routes_friends import router as friends_router
from routes.create_user import router as create_user_router
from serverconn.server import sio
import serverconn.events.connect
import serverconn.events.events_friends  # registers friend system socket events

# Import all models so Base.metadata is aware of every table before create_all()
import models.users
import models.friends
import models.message

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

@fastapi_app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    body = await request.body()
    print(f"[422] {request.method} {request.url.path}")
    print(f"      body: {body!r}")
    print(f"      errors: {exc.errors()}")
    return JSONResponse(status_code=422, content={"detail": exc.errors()})

Base.metadata.create_all(engine)  # type: ignore

fastapi_app.include_router(auth_router)
fastapi_app.include_router(user_router)
fastapi_app.include_router(friends_router)
fastapi_app.include_router(create_user_router)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)