"""Distance-based synthetic service coverage; not a validated access model."""
from math import radians,sin,cos,asin,sqrt
from collections import defaultdict
def haversine_km(lat1,lon1,lat2,lon2):
    if any(not -90<=x<=90 for x in (lat1,lat2)) or any(not -180<=x<=180 for x in (lon1,lon2)):
        raise ValueError("coordinates outside valid latitude/longitude bounds")
    dlat,dlon=radians(lat2-lat1),radians(lon2-lon1)
    a=sin(dlat/2)**2+cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return 6371.0088*2*asin(sqrt(a))
def analyse_coverage(facilities, settlements, threshold_km=5.0, uncertainty_pct=15.0):
    if not facilities or not settlements: raise ValueError("facilities and settlements must be non-empty")
    if threshold_km<=0 or not 0<=uncertainty_pct<100: raise ValueError("invalid threshold or uncertainty")
    ids=set()
    for f in facilities:
        if not f.get("facility_id") or f["facility_id"] in ids: raise ValueError("facility IDs must be unique and non-empty")
        ids.add(f["facility_id"]); haversine_km(f["latitude"],f["longitude"],f["latitude"],f["longitude"])
    seen=set(); rows=[]; regional=defaultdict(lambda:{"population":0,"covered":0,"lower":0,"upper":0,"settlements":0})
    for s in settlements:
        if not s.get("settlement_id") or s["settlement_id"] in seen: raise ValueError("settlement IDs must be unique and non-empty")
        seen.add(s["settlement_id"])
        pop=s.get("population")
        if not isinstance(pop,int) or pop<0: raise ValueError("population must be a non-negative integer")
        nearest=min((haversine_km(s["latitude"],s["longitude"],f["latitude"],f["longitude"]),f["facility_id"]) for f in facilities)
        covered=nearest[0]<=threshold_km; low=pop*(1-uncertainty_pct/100); high=pop*(1+uncertainty_pct/100)
        rows.append({"settlement_id":s["settlement_id"],"region":s["region"],"nearest_facility_id":nearest[1],"distance_km":round(nearest[0],3),"within_threshold":covered,"population_estimate":pop})
        g=regional[s["region"]]; g["population"]+=pop; g["covered"]+=pop if covered else 0; g["lower"]+=low if covered else 0; g["upper"]+=high if covered else 0; g["settlements"]+=1
    summary=[]
    for region,g in sorted(regional.items()):
        summary.append({"region":region,"settlements":g["settlements"],"population_estimate":g["population"],"covered_population_estimate":g["covered"],"coverage_pct":round(100*g["covered"]/g["population"],2) if g["population"] else None,"covered_population_uncertainty_interval":[round(g["lower"]),round(g["upper"])]})
    total=sum(x["population_estimate"] for x in summary); cov=sum(x["covered_population_estimate"] for x in summary)
    return {"project":"24","data_mode":"synthetic-only","method":"nearest facility straight-line haversine distance","threshold_km":threshold_km,"uncertainty_pct":uncertainty_pct,"overall":{"population_estimate":total,"covered_population_estimate":cov,"coverage_pct":round(100*cov/total,2) if total else None},"regional":summary,"settlements":rows,"limitations":["straight-line distance is not travel time, road-network accessibility or service availability","population estimates and uncertainty are synthetic assumptions","facility capacity, catchment overlap, seasonality, safety and terrain are not modelled","not an official equity, coverage or resource-allocation measure"]}
