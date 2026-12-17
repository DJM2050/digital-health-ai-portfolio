import pytest
from project_24_geographic_coverage.core import analyse_coverage,haversine_km
from project_24_geographic_coverage.benchmark import build_report
def test_distance_and_benchmark():
 assert haversine_km(0,0,0,1)==pytest.approx(111.195,rel=.002)
 r=build_report();assert r["data_mode"]=="synthetic-only" and len(r["regional"])==2
def test_rejects_duplicate_facility_and_invalid_population():
 f=[{"facility_id":"x","latitude":0,"longitude":0}]
 with pytest.raises(ValueError): analyse_coverage(f+f,[{"settlement_id":"s","region":"r","latitude":0,"longitude":0,"population":1}])
 with pytest.raises(ValueError): analyse_coverage(f,[{"settlement_id":"s","region":"r","latitude":0,"longitude":0,"population":-1}])
def test_zero_population_is_not_divided():
 r=analyse_coverage([{"facility_id":"x","latitude":0,"longitude":0}],[{"settlement_id":"s","region":"r","latitude":0,"longitude":0,"population":0}])
 assert r["overall"]["coverage_pct"] is None
