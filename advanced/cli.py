"""Uso: python -m advanced.cli [--llm] [--output archivo.json]
Sin --llm todo se ejecuta sin conexiones externas.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
from .engine import workflow
from .llm import evaluate
from web import DEMO

def main():
    parser=ArgumentParser(description="INVESTIG-IA V1.7 · laboratorio privado")
    parser.add_argument("--llm",action="store_true",
                        help="Solo uso local autorizado: env PUBLIC_DEMO_ONLY=0 y clave API")
    parser.add_argument("--authorize-external-processing",action="store_true",
                        help="Autoriza el envío del caso sintético al proveedor LLM configurado")
    parser.add_argument("--output",default="diagnostico_avanzado.json")
    args=parser.parse_args()
    if args.llm and not args.authorize_external_processing:
        parser.error("--llm exige --authorize-external-processing y el permiso para enviar el caso.")
    if args.llm:
        from .private_pipeline import private_analysis
        result=private_analysis(DEMO,authorized=True)
    else:
        result=workflow(DEMO)
    Path(args.output).write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Informe creado:",args.output)
    if args.llm:
        print("Observaciones provisionalmente aceptadas:",len(result["generative_review"]["accepted"]))
        print("Observaciones rechazadas:",len(result["generative_review"]["rejected"]))
        print("Las citas localizadas NO acreditan validez científica.")
    else:
        print("Hallazgos deterministas:",len(result["deterministic"]["observations"]))

if __name__=="__main__":
    main()
