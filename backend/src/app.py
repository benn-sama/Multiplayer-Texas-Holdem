from fastapi import FastAPI
import socketio
from serverconn.server import sio

fastapi_app = FastAPI()

# socketio wraps fastapi
app = socketio.ASGIApp(sio, other_asgi_app=fastapi_app)
 
# Socket.IO wraps FastAPI — all HTTP goes to FastAPI, WS goes to Socket.IO
app = socketio.ASGIApp(sio, other_asgi_app=fastapi_app)