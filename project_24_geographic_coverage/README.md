# Project 24 — Geographic Equity & Service Coverage Analytics

**Status:** Synthetic reference implementation. **Data:** synthetic only.

Implements Haversine nearest-facility distance, configurable straight-line catchment threshold, regional population-weighted coverage and a transparent population uncertainty interval. API: GET /health/live and POST /coverage. Run `python -m pytest -q project_24_geographic_coverage/tests` and `python -m project_24_geographic_coverage.benchmark`.

**Interpretation boundary:** this is not a GIS road-network routing model, travel-time estimate, health-facility capacity model or official equity score. It excludes terrain, seasonal access, facility readiness, catchment competition and actual population datasets. Synthetic uncertainty bands are scenario assumptions, not statistical confidence intervals. Do not use for funding or facility decisions.
