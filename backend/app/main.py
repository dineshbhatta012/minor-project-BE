import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import admin, auth, routes, routing, stops
from app.db.session import SessionLocal
from app.routing import graph_builder
from app.routing.congestion import get_congestion

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = SessionLocal()
    try:
        graph_data = graph_builder.get_cached_graph(db)
        graph = graph_data.graph
        logger.info(
            "Routing graph built: %d stops, %d route-nodes, %d edges, %d active routes",
            sum(1 for n in graph.nodes if n.startswith("S:")),
            sum(1 for n in graph.nodes if n.startswith("R:")),
            graph.number_of_edges(),
            len(graph_data.route_sequences),
        )
    except Exception:
        logger.exception("Failed to build routing graph at startup")
    finally:
        db.close()

    try:
        congestion = get_congestion()
        logger.info("Congestion data loaded: %d stops with scores", len(congestion))
    except Exception:
        logger.exception("Failed to load congestion data at startup")

    yield


app = FastAPI(
    title="Kathmandu Bus Route Finder API",
    description="Origin-destination bus route search for the Kathmandu Valley.",
    version="0.1.0",
    lifespan=lifespan,
)

# The frontend runs on a different origin (localhost:3000 or 3001) than this
# API (localhost:8000), so CORS must allow exactly those origins. Credentials
# are enabled because admin auth relies on the httpOnly admin_session cookie.
cors_origins = ["http://localhost:3000", "http://localhost:3001"]
logger.info("CORS allowed origins: %s", cors_origins)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(stops.router)
app.include_router(routes.router)
app.include_router(routing.router)
app.include_router(admin.router)
