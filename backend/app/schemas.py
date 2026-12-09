from pydantic import BaseModel, Field, field_validator

# Generous bounding box around the Kathmandu Valley. Writes outside this area
# are almost certainly typos, so reject them rather than silently storing bad
# coordinates.
KTM_LAT_MIN, KTM_LAT_MAX = 27.4, 27.9
KTM_LNG_MIN, KTM_LNG_MAX = 85.0, 85.7


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=200)


class StopOut(BaseModel):
    stop_id: str
    stop_name: str
    lat: float
    lng: float
    is_interchange: bool
    is_major_stop: bool
    congestion_score: float = 0.0
    congestion_loss: float = 0.0


class StopCreateRequest(BaseModel):
    stop_name: str = Field(min_length=1, max_length=200)
    lat: float = Field(ge=KTM_LAT_MIN, le=KTM_LAT_MAX)
    lng: float = Field(ge=KTM_LNG_MIN, le=KTM_LNG_MAX)
    is_interchange: bool = False
    is_major_stop: bool = False

    @field_validator("stop_name")
    @classmethod
    def validate_stop_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Stop name cannot be empty")
        return value

class StopUpdateRequest(BaseModel):
    lat: float = Field(ge=KTM_LAT_MIN, le=KTM_LAT_MAX)
    lng: float = Field(ge=KTM_LNG_MIN, le=KTM_LNG_MAX)

class RouteCreateRequest(BaseModel):
    route_name: str = Field(min_length=1, max_length=200)


class RouteStopsUpdateRequest(BaseModel):
    # A route needs at least an origin and a destination.
    stop_ids: list[str] = Field(min_length=2)

class RouteLegOut(BaseModel):
    route_id: str
    route_name: str
    operator: str | None = None
    from_stop: StopOut
    to_stop: StopOut
    # Straight endpoint-to-endpoint line. The frontend replaces this with a
    # real road-following polyline via OSRM — see lib/osrm.ts. We don't do
    # that server-side to avoid coupling the API's response time to a
    # third-party routing service's latency/rate limits.
    path: list[tuple[float, float]]  # [(lat, lng), ...]
    stop_scores: list[float] = []


class RouteSearchResult(BaseModel):
    found: bool
    transfer_count: int
    total_distance_km: float | None = None
    legs: list[RouteLegOut] = []


class RouteSearchRequest(BaseModel):
    origin_stop_id: str
    destination_stop_id: str


class RouteSummaryOut(BaseModel):
    route_id: str
    route_name: str
    short_name: str | None
    vehicle_type: str
    total_stops: int
    approx_distance_km: float | None
    start_stop_id: str | None = None
    end_stop_id: str | None = None


class RouteDetailOut(RouteSummaryOut):
    stops: list[StopOut]


class GraphStatsOut(BaseModel):
    stop_nodes: int
    route_nodes: int
    edges: int
    active_routes: int
