from fastapi import APIRouter, Depends

from domain.cases import dossier, open_case
from domain.evidence import attach_evidence, issue_decision, recuse
from domain.schemas import CaseForm, DecisionForm, EvidenceForm
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(tags=["复核与回避"])


@router.post("/turns/{clip_id}/correction", status_code=201)
def challenge(clip_id: int, form: CaseForm, actor=Depends(require("operator"))):
    with transaction() as conn:
        return open_case(conn, clip_id, actor["id"], form)


@router.get("/corrections/{case_id}")
def detail(case_id: int, actor=Depends(require("operator", "reviewer"))):
    with transaction() as conn:
        return dossier(conn, case_id)


@router.post("/corrections/{case_id}/evidence", status_code=201)
def submit(case_id: int, form: EvidenceForm, actor=Depends(require("operator", "reviewer"))):
    with transaction() as conn:
        return attach_evidence(conn, case_id, actor["id"], form)


@router.post("/corrections/{case_id}/recuse", status_code=201)
def declare(case_id: int, form: CaseForm, actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return recuse(conn, case_id, actor["id"], form)


@router.post("/corrections/{case_id}/decision")
def decide(case_id: int, form: DecisionForm, actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return issue_decision(conn, case_id, actor["id"], form)
