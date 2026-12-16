"""Versioned mock metadata catalog; identifiers are synthetic and not DHIS2 IDs."""
from copy import deepcopy
METADATA_VERSION="demo-2026.1"
DATASETS={
 "SYNTH-DS-MNCH-MONTHLY":{"name":"Synthetic MNCH Monthly Aggregate","periodType":"Monthly","dataElements":["SYNTH-DE-ANC1","SYNTH-DE-FACDEL","SYNTH-DE-PNC48H"]}
}
ORG_UNITS={"SYNTH-OU-001":{"name":"Synthetic Demonstration Facility","level":4,"parent":"SYNTH-OU-DISTRICT"}}
DATA_ELEMENTS={
 "SYNTH-DE-ANC1":{"name":"First antenatal care contact count","valueType":"INTEGER","aggregationType":"SUM","dataset":"SYNTH-DS-MNCH-MONTHLY"},
 "SYNTH-DE-FACDEL":{"name":"Facility delivery count","valueType":"INTEGER","aggregationType":"SUM","dataset":"SYNTH-DS-MNCH-MONTHLY"},
 "SYNTH-DE-PNC48H":{"name":"Postnatal contact within 48 hours count","valueType":"INTEGER","aggregationType":"SUM","dataset":"SYNTH-DS-MNCH-MONTHLY"}
}
def catalog():
 return {"metadata_version":METADATA_VERSION,"mode":"synthetic-mock-catalog","dataSets":deepcopy(DATASETS),"organisationUnits":deepcopy(ORG_UNITS),"dataElements":deepcopy(DATA_ELEMENTS)}
