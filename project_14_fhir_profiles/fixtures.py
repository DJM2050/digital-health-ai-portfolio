"""Positive and negative synthetic fixtures for selected local profiles."""
PATIENT_PROFILE="https://portfolio.example.org/fhir/StructureDefinition/community-patient"
OBSERVATION_PROFILE="https://portfolio.example.org/fhir/StructureDefinition/community-observation"
CASES=[
 {"case_id":"patient-valid-001","profile":PATIENT_PROFILE,"expected_valid":True,"resource":{"resourceType":"Patient","id":"synthetic-p-001","meta":{"profile":[PATIENT_PROFILE]},"identifier":[{"system":"https://example.org/id","value":"SYNTH-P-001"}],"name":[{"family":"Example","given":["Alex"]}]}},
 {"case_id":"patient-missing-identifier","profile":PATIENT_PROFILE,"expected_valid":False,"resource":{"resourceType":"Patient","id":"synthetic-p-002","name":[{"text":"Synthetic Person"}]}},
 {"case_id":"patient-empty-name","profile":PATIENT_PROFILE,"expected_valid":False,"resource":{"resourceType":"Patient","id":"synthetic-p-003","identifier":[{"value":"SYNTH-P-003"}],"name":[]}},
 {"case_id":"observation-valid-001","profile":OBSERVATION_PROFILE,"expected_valid":True,"resource":{"resourceType":"Observation","id":"synthetic-o-001","status":"final","code":{"coding":[{"system":"http://loinc.org","code":"8480-6"}]},"subject":{"reference":"Patient/synthetic-p-001"}}},
 {"case_id":"observation-invalid-status","profile":OBSERVATION_PROFILE,"expected_valid":False,"resource":{"resourceType":"Observation","status":"done","code":{"text":"Synthetic observation"},"subject":{"reference":"Patient/synthetic-p-001"}}},
 {"case_id":"observation-missing-subject","profile":OBSERVATION_PROFILE,"expected_valid":False,"resource":{"resourceType":"Observation","status":"preliminary","code":{"text":"Synthetic observation"}}},
 {"case_id":"wrong-resource-type","profile":OBSERVATION_PROFILE,"expected_valid":False,"resource":{"resourceType":"Patient","id":"synthetic-p-004","identifier":[{"value":"SYNTH-P-004"}],"name":[{"text":"Synthetic Person"}]}},
 {"case_id":"profile-not-declared","profile":PATIENT_PROFILE,"expected_valid":False,"resource":{"resourceType":"Patient","id":"synthetic-p-005","meta":{"profile":["https://other.example/profile"]},"identifier":[{"value":"SYNTH-P-005"}],"name":[{"text":"Synthetic Person"}]}}
]
