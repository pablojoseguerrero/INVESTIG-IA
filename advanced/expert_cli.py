"""CLI local V1.5; nunca subir expedientes ni evaluaciones individuales a GitHub.

python -m advanced.expert_cli template --output-dir evaluaciones_locales
python -m advanced.expert_cli agreement --cases evaluaciones_locales/cases.json \
   --ratings evaluaciones_locales/ratings.csv --rater-a E1 --rater-b E2
"""
from argparse import ArgumentParser
from dataclasses import asdict
from pathlib import Path
import json
from advanced.benchmark import SCENARIOS
from advanced.expert_validation import (
    blind_templates, export_form, parse_ratings, agreement_report, validate_review_package
)

def synthetic_cases():
    return [
        {"case_id":s.id, "research_type":s.research_type, "objective":s.objective}
        for s in SCENARIOS
    ]

def main():
    parser=ArgumentParser(description="INVESTIG-IA V1.5 · Validación con expertos")
    sub=parser.add_subparsers(dest="command",required=True)
    t=sub.add_parser("template",help="Crear plantillas sintéticas en carpeta local")
    t.add_argument("--output-dir",default="evaluaciones_locales")
    a=sub.add_parser("agreement",help="Calcular concordancia de dos evaluadores")
    a.add_argument("--cases",required=True)
    a.add_argument("--ratings",required=True)
    a.add_argument("--rater-a",required=True)
    a.add_argument("--rater-b",required=True)
    a.add_argument("--output",default="evaluaciones_locales/resumen_agregado.json")
    args=parser.parse_args()
    if args.command=="template":
        destination=Path(args.output_dir)
        destination.mkdir(parents=True,exist_ok=True)
        package=blind_templates(synthetic_cases())
        (destination/"cases.json").write_text(json.dumps(package,ensure_ascii=False,indent=2),encoding="utf-8")
        (destination/"ratings.csv").write_text(export_form(package["cases"]),encoding="utf-8")
        print("Plantillas generadas:",destination)
        print("Sin evaluaciones reales; editar ratings.csv localmente.")
        return
    package=json.loads(Path(args.cases).read_text(encoding="utf-8"))
    cases=package.get("cases")
    if not isinstance(cases,list) or not cases:
        raise ValueError("Archivo de casos inválido")
    ratings=parse_ratings(Path(args.ratings).read_text(encoding="utf-8-sig"))
    checks=validate_review_package(cases,ratings)
    if not checks["all_evidence_locatable"]:
        raise ValueError("Citas sin respaldo literal: "+str(checks["issues"]))
    result=agreement_report(ratings,{c["case_id"] for c in cases},args.rater_a,args.rater_b)
    # Un informe agregado puede retener identificadores de casos, pero nunca incluir textos privados.
    path=Path(args.output)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Informe agregado:",path)
    print("Casos pareados:",result["paired_count"],"Discrepancias:",result["disagreement_count"])
    print("Kappa:",result["cohen_kappa"],"(None = indefinido/no calculable)")
if __name__=="__main__":
    main()
