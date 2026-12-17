import json
from pathlib import Path
from .core import analyse_coverage
def build_report():
 facilities=[{"facility_id":"F-N","latitude":9.03,"longitude":38.74},{"facility_id":"F-S","latitude":8.98,"longitude":38.75}]
 settlements=[{"settlement_id":f"S{i}","region":"Central" if i<3 else "South","latitude":9.01-(i*.012),"longitude":38.73+(i*.006),"population":800+i*120} for i in range(6)]
 return analyse_coverage(facilities,settlements,5,15)
def main():
 r=build_report(); p=Path("project_24_geographic_coverage/output");p.mkdir(parents=True,exist_ok=True);(p/"coverage-report.json").write_text(json.dumps(r,indent=2)+"\n")
 print({"settlements":len(r["settlements"]),"overall":r["overall"]})
if __name__=="__main__":main()
