"""Government/on-prem deployment control assessment.

This checks evidence supplied by an operator. It does not certify compliance or
represent endorsement, approval or collaboration by any government institution.
"""
REQUIRED_CONTROLS={
 "data_residency_documented":"data residency and system-boundary documentation",
 "external_egress_restricted":"external network egress restricted and tested",
 "encryption_at_rest":"encryption at rest configured",
 "encryption_in_transit":"TLS/mTLS transport protection configured",
 "managed_secrets":"managed secrets and key-rotation process",
 "signed_images":"container/image signatures verified",
 "vulnerability_scan":"image and dependency scans reviewed",
 "rbac_verified":"least-privilege roles tested",
 "backup_restore_tested":"backup and restore test evidence",
 "offline_install_tested":"offline installation rehearsal completed",
 "monitoring_configured":"security and service monitoring configured",
 "operator_runbook":"operator and incident runbooks approved",
 "data_controller_approval":"data-controller authorization documented",
 "security_authority_approval":"security authority approval documented",
 "clinical_owner_approval":"clinical owner approval documented for health use",
}

def evaluate_readiness(evidence:dict)->dict:
    missing=sorted(key for key in REQUIRED_CONTROLS if evidence.get(key) is not True)
    present=sorted(key for key in REQUIRED_CONTROLS if evidence.get(key) is True)
    return {"ready_for_authorized_deployment":not missing,
      "controls_total":len(REQUIRED_CONTROLS),"controls_evidenced":len(present),
      "missing_controls":missing,"evidenced_controls":present,
      "institutional_endorsement":"not_claimed","deployment_performed":False,
      "decision":"ready_for_authorized_review" if not missing else "not_ready"}
