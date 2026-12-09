# Khipus.ai Hackathon — Submission draft

**Project Name:** INVESTIG-IA — Research Coherence Diagnostic Assistant  
**Team Name:** INVESTIG-IA  
**Team Members:** PABLO JOSE GUERRERO — Prototype developer and project coordinator. **Email and phone pending.**  
**Submission Theme:** AI for Social Good

## Project Description (max 200 words)

INVESTIG-IA is a research-methodology support application designed for higher education. It helps students, teachers and thesis advisors identify possible inconsistencies between research questions, objectives, study scope, variables or categories and instruments. The current publicly demonstrable prototype uses transparent heuristic rules to review a synthetic research proposal, display findings and generate downloadable reports. Each diagnostic observation includes an evidence excerpt, a methodological explanation and a recommendation for human review. The aim is to improve access to early methodological feedback, especially where individualized advisory resources are limited. The system is not a substitute for expert supervision and does not certify research quality.

## Technologies Used

Python, FastAPI, Pydantic, Uvicorn, ReportLab, python-docx, HTML/CSS/JavaScript, pytest and Docker. The broader, separately packaged research version provides optional integration pathways for generative models, LangGraph, Chroma and MCP; those external integrations are **not active** in the public demo.

## Implementation Details (max 300 words)

The demonstrator runs a FastAPI web application backed by a deterministic research coherence checker. Users can load one synthetic example of an educational research project and invoke a five-rule evaluation. Four logical stages organize the process: input normalization, methodology checking, operational-criteria consultation and audit consolidation. A rule verifies whether the required proposal sections are present; two lexical rules flag potential misalignment between question, objective and problem category; a design-scope rule detects intervention or impact evaluation verbs within a study described as propositional without implementation; and a final rule requests expert verification of the alignment between methodology and instruments. Findings retain explicit labels and evidence, without inventing a numerical quality score. The application exports PDF, Word and JSON reports. Docker and Render Blueprint configuration support reproducible deployment. In the public mode, the backend rejects changes to the synthetic case, external sources, uploads and remote-model options. Integration with generative AI and semantic retrieval remains an explicitly optional, unverified development track rather than a demonstrated capability.

## Innovation and Creativity (max 150 words)

INVESTIG-IA treats a research project as a network of methodological relationships rather than a standalone text to be proofread. Its distinctive feature is an explainable diagnosis: every flagged inconsistency is linked to an explicit criterion, observable evidence and an actionable recommendation. The public demo separates verified rules from optional generative analysis, preventing unvalidated LLM suggestions from being presented as scientific fact. The design prioritizes human oversight, transparent limitations and reproducible evaluation.

## Real-world Impact (max 200 words)

Research students frequently receive feedback late in the proposal-writing process, when inconsistencies between objectives, research design and instruments have already spread across the document. INVESTIG-IA addresses this need by offering rapid, structured preliminary feedback that can support tutoring and academic advising. Its accessible browser interface and downloadable reports could help users prepare more coherent drafts before seeking expert review. Potential impact includes earlier identification of issues, improved methodological awareness and more efficient human mentoring. These benefits remain hypotheses until validated with researchers and thesis advisors using representative cases.

## Ethics and Responsible AI (max 100 words)

The public demonstration processes synthetic information only and blocks file uploads and external AI requests. Diagnostic rules are heuristics, not expert judgments or certificates. Findings are traceable and require human verification. No API keys, private theses or personal academic files are included in the public repository. Any future version that processes real research documents will need consent, appropriate access control, usage limits, data retention policies and independent evaluation.

**GitHub Repository:** https://github.com/pablojoseguerrero/INVESTIG-IA  
**Demo Link (video):** PENDING — recorded demonstration URL to be added.  
**Live application URL:** PENDING — Render deployment not completed.  
**Primary contact:** PABLO JOSE GUERRERO — email and phone PENDING.  
**Submission Date:** PENDING — enter on official submission.
