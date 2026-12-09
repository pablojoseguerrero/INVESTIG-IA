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
    parser=ArgumentParser(description="INVESTIG-IA V1.2")
    parser.add_argument("--llm",action="store_true",
                        help="Solo uso local autorizado: env PUBLIC_DEMO_ONLY=0 y clave API")
    parser.add_argument("--output",default="diagnostico_avanzado.json")
    args=parser.parse_args()
    result=workflow(DEMO,llm=args.llm,invoke_model=evaluate if args.llm else None)
    Path(args.output).write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Informe creado:",args.output)
    print("Hallazgos deterministas:",len(result["deterministic"]["observations"]))
    print("Observaciones LLM no validadas:",len(result["generative"]["observations"]))

if __name__=="__main__":
    main()
