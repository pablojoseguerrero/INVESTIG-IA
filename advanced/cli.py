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
    parser=ArgumentParser(description="INVESTIG-IA V1.6 · laboratorio privado")
    parser.add_argument("--llm",action="store_true",
                        help="Solo uso local autorizado: env PUBLIC_DEMO_ONLY=0 y clave API")
    parser.add_argument("--authorize-external-processing",action="store_true",
                        help="Autoriza el envío del caso sintético al proveedor LLM configurado")
    parser.add_argument("--output",default="diagnostico_avanzado.json")
    args=parser.parse_args()
    if args.llm and not args.authorize_external_processing:
        parser.error("--llm exige --authorize-external-processing y el permiso para enviar el caso.")
    model=(lambda project,passages:evaluate(project,passages,authorized=True)) if args.llm else None
    result=workflow(DEMO,llm=args.llm,invoke_model=model)
    Path(args.output).write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Informe creado:",args.output)
    print("Hallazgos deterministas:",len(result["deterministic"]["observations"]))
    print("Observaciones LLM no validadas:",len(result["generative"]["observations"]))

if __name__=="__main__":
    main()
