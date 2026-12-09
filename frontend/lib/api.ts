import {
  RouteDetail,
  RouteSearchRequest,
  RouteSearchResult,
  RouteSummary,
  Stop,
} from "@/types/route";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "";

export async function fetchStops(): Promise<Stop[]> {
  const res = await fetch(`${API_URL}/stops`);
  if (!res.ok) throw new Error(`Failed to load stops (${res.status})`);
  return res.json();
}

export async function fetchRoutes(): Promise<RouteSummary[]> {
  const res = await fetch(`${API_URL}/routes`);
  if (!res.ok) throw new Error(`Failed to load routes (${res.status})`);
  return res.json();
}

export async function fetchRouteDetail(routeId: string): Promise<RouteDetail> {
  const res = await fetch(`${API_URL}/routes/${encodeURIComponent(routeId)}`);
  if (!res.ok) throw new Error(`Failed to load route (${res.status})`);
  return res.json();
}

export async function searchRoute(payload: RouteSearchRequest): Promise<RouteSearchResult> {
  const res = await fetch(`${API_URL}/route/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(`Route search failed (${res.status})`);
  return res.json();
}

export async function updateStopCoordinates(
  stopId: string,
  lat: number,
  lng: number
): Promise<Stop> {
  const res = await fetch(`${API_URL}/stops/${encodeURIComponent(stopId)}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify({ lat, lng }),
  });
  if (!res.ok) throw new Error(`Failed to update stop (${res.status})`);
  return res.json();
}

export async function removeStopFromRoute(
  routeId: string,
  sequenceNo: number
): Promise<RouteDetail> {
  const res = await fetch(
    `${API_URL}/routes/${encodeURIComponent(routeId)}/stops/${sequenceNo}`,
    { method: "DELETE", credentials: "include" }
  );
  if (!res.ok) throw new Error(`Failed to remove stop from route (${res.status})`);
  return res.json();
}

export async function updateRouteStops(
  routeId: string,
  stopIds: string[]
): Promise<RouteDetail> {
  const res = await fetch(`${API_URL}/routes/${encodeURIComponent(routeId)}/stops`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify({ stop_ids: stopIds }),
  });
  if (!res.ok) throw new Error(`Failed to update route stops (${res.status})`);
  return res.json();
}

export async function createStop(payload: {
  stop_name: string;
  lat: number;
  lng: number;
  is_interchange?: boolean;
  is_major_stop?: boolean;
}): Promise<Stop> {
  const res = await fetch(`${API_URL}/stops`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(`Failed to create stop (${res.status})`);
  return res.json();
}

export async function createRoute(routeName: string): Promise<RouteSummary> {
  const res = await fetch(`${API_URL}/routes`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify({ route_name: routeName.trim() }),
  });
  if (!res.ok) throw new Error(`Failed to create route (${res.status})`);
  return res.json();
}
export async function adminLogin(username: string, password: string) {
  const res = await fetch(`${API_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify({ username, password }),
  });
  if (!res.ok) throw new Error("Login failed");
}

export async function adminLogout() {
  const res = await fetch(`${API_URL}/auth/logout`, {
    method: "POST",
    credentials: "include",
  });
  if (!res.ok) throw new Error("Logout failed");
}