"""Synthetic FHIR R4 resources; identifiers and values are fictional."""
PATIENTS = [{
    "resourceType":"Patient","id":"demo-patient-001","active":True,
    "name":[{"use":"official","family":"Example","given":["Aster"]}],
    "gender":"female","birthDate":"1990-01-01"
}]
OBSERVATIONS = [{
    "resourceType":"Observation","id":"demo-observation-001","status":"final",
    "code":{"text":"Synthetic example observation"},
    "subject":{"reference":"Patient/demo-patient-001"},
    "valueString":"Synthetic demonstration value; not a real clinical measurement."
}]
