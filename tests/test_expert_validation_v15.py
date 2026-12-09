import csv
import io
import pytest
from advanced.benchmark import SCENARIOS
from advanced.expert_validation import (
    Rating,split_for,blind_templates,parse_ratings,agreement_report,
    validate_review_package,export_form,
)
from advanced.expert_cli import synthetic_cases


def test_split_is_stable_and_valid():
    for case in synthetic_cases():
        assert split_for(case["case_id"]) == split_for(case["case_id"])
        assert split_for(case["case_id"]) in {"development","validation","holdout"}


def test_blind_case_templates_hide_labels():
    source=synthetic_cases()
    package=blind_templates(source)
    assert len(package["cases"])==9
    assert all("expected_alert" not in c and "detected_alert" not in c for c in package["cases"])
    assert "rater_id" in package["rater_form_columns"]


def test_template_has_no_ratings():
    content=export_form(synthetic_cases())
    lines=list(csv.DictReader(io.StringIO(content)))
    assert len(lines)==9
    assert all(x["label"]=="" and x["rater_id"]=="" for x in lines)


def test_parse_requires_evidence_and_valid_label():
    csv_text="case_id,rater_id,label,evidence,note\nB01,E1,alerta,Implementar,Observación\n"
    assert parse_ratings(csv_text)[0].label=="alerta"
    with pytest.raises(ValueError):
        parse_ratings(csv_text.replace("alerta,Implementar","incorrecta,Implementar"))
    with pytest.raises(ValueError):
        parse_ratings(csv_text.replace(",Implementar,",",,"))


def test_duplicate_ratings_rejected():
    data="case_id,rater_id,label,evidence,note\nB01,E1,alerta,Implementar,ok\nB01,E1,alerta,Implementar,ok\n"
    with pytest.raises(ValueError):
        parse_ratings(data)


def test_agreement_with_disagreement_and_missing():
    ratings=[
        Rating("C1","E1","alerta","texto",""),
        Rating("C1","E2","sin_alerta","texto",""),
        Rating("C2","E1","sin_alerta","texto",""),
    ]
    result=agreement_report(ratings,{"C1","C2"},"E1","E2")
    assert result["paired_count"]==1
    assert result["agreement"]==0
    assert result["disagreement_count"]==1
    assert result["missing_pairs"]==["C2"]
    assert result["disagreements"][0]["resolution"]=="adjudicacion_pendiente"


def test_kappa_normal_and_degenerate():
    ratings=[
        Rating("1","A","alerta","texto",""),Rating("1","B","alerta","texto",""),
        Rating("2","A","sin_alerta","texto",""),Rating("2","B","sin_alerta","texto",""),
    ]
    result=agreement_report(ratings,{"1","2"},"A","B")
    assert result["cohen_kappa"]==1.0
    degenerate=[
        Rating("1","A","alerta","texto",""),Rating("1","B","alerta","texto","")
    ]
    assert agreement_report(degenerate,{"1"},"A","B")["cohen_kappa"] is None


def test_citation_located_and_missing():
    case=synthetic_cases()[0]
    good=[Rating(case["case_id"],"E1","alerta","Implementar","")]
    bad=[Rating(case["case_id"],"E2","alerta","Una cita completamente inexistente","")]
    assert validate_review_package([case],good)["all_evidence_locatable"]
    assert not validate_review_package([case],bad)["all_evidence_locatable"]


def test_invalid_foreign_case_rejected():
    with pytest.raises(ValueError):
        agreement_report([Rating("other","A","alerta","x","")],{"C1"},"A","B")


def test_unequal_raters_rejected():
    with pytest.raises(ValueError):
        agreement_report([],{"C1"},"A","A")
