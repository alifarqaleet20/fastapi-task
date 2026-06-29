import datetime
from typing import Any, Dict, List

import httpx
from fastapi import APIRouter, HTTPException, Query, status

router = APIRouter(prefix="/weather", tags=["Weather"])

_OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

# Human-readable WMO weather interpretation codes (subset)
_WMO_DESCRIPTIONS: Dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def _parse_date(date_str: str) -> datetime.date:
    """Parse a YYYY-MM-DD string into a datetime.date; raise 422 on failure."""
    try:
        return datetime.date.fromisoformat(date_str)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid date format '{date_str}'. Expected YYYY-MM-DD (e.g. 2024-07-15).",
        )


@router.get(
    "/forecast",
    status_code=status.HTTP_200_OK,
    summary="Get a 7-day weather forecast",
)
def get_forecast(
    date: str = Query(..., description="Start date in YYYY-MM-DD format"),
    latitude: float = Query(33.6844, description="Latitude (decimal degrees)"),
    longitude: float = Query(73.0479, description="Longitude (decimal degrees)"),
) -> Dict[str, Any]:
    """
    Return a 7-day weather forecast from Open-Meteo for the given location.

    - **date**: Start date (YYYY-MM-DD) — required.
    - **latitude**: Decimal latitude (default 33.6844 — Islamabad, Pakistan).
    - **longitude**: Decimal longitude (default 73.0479 — Islamabad, Pakistan).

    Raises **422** if the date is malformed, **502** if Open-Meteo is unavailable.
    """
    start_date = _parse_date(date)
    end_date = start_date + datetime.timedelta(days=6)

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode,windspeed_10m_max",
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "timezone": "auto",
    }

    try:
        response = httpx.get(_OPEN_METEO_URL, params=params, timeout=10.0)
        response.raise_for_status()
        data = response.json()
    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Weather service unavailable",
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Weather service unavailable",
        )

    # Validate that the API returned the expected structure
    if "error" in data or "daily" not in data:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Weather service unavailable",
        )

    daily = data["daily"]
    dates: List[str] = daily.get("time", [])
    max_temps: List[float] = daily.get("temperature_2m_max", [])
    min_temps: List[float] = daily.get("temperature_2m_min", [])
    precipitations: List[float] = daily.get("precipitation_sum", [])
    weather_codes: List[int] = daily.get("weathercode", [])
    wind_speeds: List[float] = daily.get("windspeed_10m_max", [])

    forecast_days = []
    for i, day_date in enumerate(dates):
        code = weather_codes[i] if i < len(weather_codes) else None
        forecast_days.append(
            {
                "date": day_date,
                "max_temp_c": max_temps[i] if i < len(max_temps) else None,
                "min_temp_c": min_temps[i] if i < len(min_temps) else None,
                "precipitation_mm": precipitations[i] if i < len(precipitations) else None,
                "windspeed_kmh": wind_speeds[i] if i < len(wind_speeds) else None,
                "weather_code": code,
                "weather_description": _WMO_DESCRIPTIONS.get(code, "Unknown") if code is not None else "Unknown",
            }
        )

    return {
        "location": {
            "latitude": latitude,
            "longitude": longitude,
        },
        "forecast_period": {
            "start": start_date.isoformat(),
            "end": end_date.isoformat(),
        },
        "daily": forecast_days,
    }
