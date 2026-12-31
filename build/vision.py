"""Machine Map - Vision 2030 research path page content.

This page is the public-facing research identity: the spine, the two bridges,
the IEEE MegaTrends 2030 evidence, and a branching decision tree whose evidence
links point to public artefacts rather than files on this machine.
"""

VISION = {
    "title": "Vision 2030: Research Path",
    "lede": "A funded PhD researcher in trustworthy, energy-efficient edge AI, with a verifiable public record by 2030.",
    "spine": "Trustworthy, energy-efficient edge AI",
    "bridges": "Verifiable and quantum-safe distributed systems; quantum computing literacy",
    "horizon": "2026 to 2030",
    "north_star": (
        "By the end of 2030 I am a funded PhD researcher in trustworthy, energy-efficient edge AI, "
        "with a clear research identity, three to five peer-reviewed outputs, a reproducible open-source "
        "research tool in use, and a credible path to research impact for Africa."
    ),
    "why": [
        "The identity is built on evidence that already exists: NeuroScan (PyTorch, Grad-CAM, FastAPI), "
        "a from-scratch NumPy and SciPy optical-flow and background-subtraction pipeline, a custom ONNX "
        "wake-word model, bare-metal C and ARM RTOS work, the EdgeGuard AI-safety specification, and "
        "production Laravel systems with hundreds of passing tests.",
        "The gap is not building. The gap is research proof: peer-reviewed papers, preprints, mentors, "
        "a live public research presence, and one sharp question. Every year from now ships at least one "
        "thing a stranger can verify: a paper, a preprint, a repository, a demo, a talk, or a deployed site.",
    ],
    "megatrends_intro": (
        "The IEEE Future Directions Committee's MegaTrends 2030 report (2026) lists 30 technology "
        "predictions across five megatrends: AI, Energy, Health, Space Tech, and Physical AI. The report's "
        "own summary says trust, governance, and human-AI interaction will be enablers of scale rather than "
        "compliance afterthoughts. Three of the five megatrends point directly at this plan."
    ),
    "megatrends": [
        ("AI", "Model explainability becomes full and controllable within five years.",
         "NeuroScan and Grad-CAM become a research line on explainable medical and edge AI."),
        ("AI", "New types of computing (quantum, analog, in-memory, neuromorphic, energy-efficient) within five years.",
         "Quantum is a component of computing evolution, not a standalone megatrend: keep it as a bridge."),
        ("AI", "Guaranteed data privacy, safety and guardrails; sovereign AI.",
         "EdgeGuard and the governance work become a research programme on trustworthy systems."),
        ("Physical AI", "Trustworthy and reliable AI plus cybersecurity across the full stack from edge devices to enterprise IT.",
         "Matches the exact combination of embedded, systems, and security work already on this machine."),
        ("Physical AI", "Energy-efficient intelligence: edge and hybrid architectures reduce energy use within two years.",
         "Defines the measurable research question: accuracy versus latency, memory and energy on constrained hardware."),
        ("Health", "Accessible early disease diagnostics and biomarkers reach practice within five years.",
         "NeuroScan becomes a prototype for low-resource screening rather than a student project."),
    ],
    "phases": [
        ("Phase 0: Foundation and proof (now to June 2027)",
         "Narrow, ship research artefacts, find a mentor. Extend NeuroScan into a paper-grade experiment, "
         "build one post-quantum or hash-based signature prototype, finish Qiskit basics, read ten to twenty "
         "papers with annotated notes, email five professors, and apply to one summer 2027 research placement."),
        ("Phase 1: Produce and apply (July 2027 to July 2028)",
         "Turn the final-year project into a research prototype and a writing sample. Produce one or two "
         "papers or preprints, one polished open-source research tool, take IELTS if required, request three "
         "referees, and submit eight to twelve funded PhD or research-master's applications."),
        ("Phase 2: Enter and specialise (July 2028 to December 2029)",
         "Start a funded PhD, or a research-assistant bridge if funding slips. Submit a first-author paper "
         "within twelve months, present at one conference or workshop, join a reading group, and co-author "
         "with at least one other researcher."),
        ("Phase 3: Consolidate (2030)",
         "Defend the thesis proposal, reach three to five cumulative outputs with at least two first-author, "
         "ship a research tool with external users or citations, and choose the post-PhD track with a mapped "
         "2031 to 2036 plan."),
    ],
    "kpis": [
        ("2027", "One preprint or workshop submission; twenty annotated papers; two mentors; one summer research placement."),
        ("2028", "One or two peer-reviewed or workshop papers; final-year report as writing sample; graduation; funded offer secured."),
        ("2029", "One or two submissions including a first-author paper; one conference talk; one grant or travel award."),
        ("2030", "Three to five cumulative outputs; thesis proposal defended; research tool with users; post-PhD plan."),
    ],
    "links": [
        ("Portfolio", "https://mafking188.github.io/portfolio/"),
        ("GitHub", "https://github.com/MAFKING188"),
        ("LinkedIn", "https://www.linkedin.com/in/mafuleti-luwi-24b59921a/"),
        ("E-Voting blockchain survey", "https://mafking188.github.io/portfolio/docs/E-Voting_Blockchain_Survey.pdf"),
        ("EdgeGuard pitch", "https://mafking188.github.io/portfolio/docs/EDGEGUARD_PITCH.tex"),
    ],
}

# Branching research path. Evidence is a public URL (skipped by the local
# disk validator); the node structure follows the same schema as the domain
# decision trees. Every leaf carries a career outcome.
VISION_TREE = {
    "id": "vis-root",
    "title": "Vision 2030: research entry",
    "description": "A funded PhD in trustworthy, energy-efficient edge AI, built from public, verifiable evidence.",
    "children": [
        {
            "id": "vis-phase0",
            "title": "Phase 0: Foundation and proof",
            "description": "Now to June 2027. Ship research artefacts, get a mentor, deploy the public record.",
            "hours": 120,
            "difficulty": 3,
            "children": [
                {
                    "id": "vis-presence",
                    "title": "Public research presence",
                    "description": "Deploy the portfolio and Machine Map on GitHub Pages and publish this research path.",
                    "evidence": "https://mafking188.github.io/portfolio/",
                    "evidence_label": "mafking188.github.io/portfolio",
                    "hours": 6,
                    "difficulty": 1,
                    "career": "research",
                },
                {
                    "id": "vis-neuroscan",
                    "title": "Paper-grade NeuroScan experiment",
                    "description": "Reproducible split, baselines, Grad-CAM evaluation, error analysis and limitations, written as a four to six page preprint.",
                    "evidence": "https://mafking188.github.io/portfolio/forge.html",
                    "evidence_label": "portfolio/forge.html",
                    "hours": 40,
                    "difficulty": 4,
                    "prereqs": ["vis-presence"],
                    "career": "research",
                },
                {
                    "id": "vis-pqc",
                    "title": "Post-quantum or hash-based prototype",
                    "description": "Benchmark one post-quantum signature or hash-based scheme for a constrained or blockchain use case, with a report and open repository.",
                    "hours": 30,
                    "difficulty": 4,
                    "career": "research",
                },
                {
                    "id": "vis-quantum",
                    "title": "Quantum computing literacy",
                    "description": "Qiskit basics plus one implemented quantum algorithm, written up as a plain-language post for systems engineers.",
                    "hours": 20,
                    "difficulty": 3,
                    "career": "research",
                },
                {
                    "id": "vis-mentor",
                    "title": "Two research mentors",
                    "description": "Email five professors with a three-sentence introduction, one concrete question and one link to your work; offer to volunteer on a project.",
                    "hours": 8,
                    "difficulty": 2,
                    "career": "research",
                },
            ],
        },
        {
            "id": "vis-phase1",
            "title": "Phase 1: Produce and apply",
            "description": "July 2027 to July 2028. Final-year project as a research prototype, one or two papers or preprints, and funded applications.",
            "hours": 200,
            "difficulty": 4,
            "prereqs": ["vis-phase0"],
            "children": [
                {
                    "id": "vis-pfe",
                    "title": "Final-year project as research prototype",
                    "description": "Choose a project in the spine and treat it as a paper factory, not only a credit.",
                    "hours": 120,
                    "difficulty": 4,
                    "prereqs": ["vis-neuroscan"],
                    "career": "research",
                },
                {
                    "id": "vis-papers",
                    "title": "First-author submission",
                    "description": "Submit one or two peer-reviewed or workshop papers or arXiv preprints, plus the final-year report as a writing sample.",
                    "evidence": "https://mafking188.github.io/portfolio/research.html",
                    "evidence_label": "portfolio/research.html",
                    "hours": 60,
                    "difficulty": 4,
                    "prereqs": ["vis-pfe"],
                    "career": "research",
                },
                {
                    "id": "vis-apply",
                    "title": "Funded PhD and scholarship applications",
                    "description": "Shortlist fifteen supervisors whose recent papers you read, email eight, prepare an academic CV, statement of purpose, writing sample and three referees, and submit eight to twelve funded options.",
                    "hours": 40,
                    "difficulty": 3,
                    "prereqs": ["vis-mentor"],
                    "career": "research",
                },
            ],
        },
        {
            "id": "vis-phase2",
            "title": "Phase 2: Enter and specialise",
            "description": "July 2028 to December 2029. Funded PhD or research-assistant bridge, first-author paper, conference talk and collaboration.",
            "hours": 180,
            "difficulty": 4,
            "prereqs": ["vis-phase1"],
            "children": [
                {
                    "id": "vis-phd",
                    "title": "Funded PhD or RA bridge",
                    "description": "Start a funded PhD, or take a research-assistant or research-engineer role and reapply in 2029 with more publications.",
                    "hours": 20,
                    "difficulty": 4,
                    "prereqs": ["vis-apply"],
                    "career": "research",
                },
                {
                    "id": "vis-firstpaper",
                    "title": "First-author paper and conference talk",
                    "description": "Submit a first-author paper within twelve months of starting and present at one conference or workshop; join a weekly reading group and co-author with one other researcher.",
                    "hours": 80,
                    "difficulty": 5,
                    "prereqs": ["vis-phd"],
                    "career": "research",
                },
                {
                    "id": "vis-tool",
                    "title": "Open benchmark or research tool",
                    "description": "Ship a reproducible codebase or benchmark that others can cite and use, with tests, documentation and a demo.",
                    "evidence": "https://github.com/MAFKING188/Multi-object-motion-estimation",
                    "evidence_label": "github.com/MAFKING188/Multi-object-motion-estimation",
                    "hours": 40,
                    "difficulty": 4,
                    "prereqs": ["vis-phd"],
                    "career": "research",
                },
            ],
        },
        {
            "id": "vis-phase3",
            "title": "Phase 3: Consolidate by 2030",
            "description": "Defend the thesis proposal, reach three to five cumulative outputs, and choose the post-PhD track.",
            "hours": 120,
            "difficulty": 4,
            "prereqs": ["vis-phase2"],
            "children": [
                {
                    "id": "vis-thesis",
                    "title": "Thesis proposal defended",
                    "description": "Turn the scouting work into a defended proposal with a clear question, method, evaluation plan and feasibility argument.",
                    "hours": 80,
                    "difficulty": 5,
                    "prereqs": ["vis-firstpaper"],
                    "career": "research",
                },
                {
                    "id": "vis-outputs",
                    "title": "Three to five outputs and a post-PhD plan",
                    "description": "At least two first-author outputs, one tool with external users or citations, one international presentation, and a mapped 2031 to 2036 plan.",
                    "hours": 40,
                    "difficulty": 4,
                    "prereqs": ["vis-tool"],
                    "career": "research",
                },
            ],
        },
    ],
}
