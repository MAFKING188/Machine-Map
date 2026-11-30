"""Machine Map — authored domain narratives.

Each domain page gains a narrative, a set of artefact highlights, a learning
path ordered against the real material on disk, and links to the career
dossiers that domain leads to.
"""

from content import E

DOMAINS = {

"programming": {
    "narrative": [
        "This is the largest domain on the machine by a wide margin: 106,027 files, 5.80 gigabytes, across seven roots. The weight sits in the CYCLE tree, which carries 105,861 files on its own, and that number is a warning as much as a boast. A single course tree that accumulates build artefacts, virtual environments, compiled object files and notebook checkpoints will always look enormous. The interesting signal is in the other six roots, which are small, hand written and deliberate.",
        "The deliberate work is the C++ and C material. A stock simulator, a plain C version of the same thing, and an object oriented rewrite, sitting next to the ESIPAP course notes. That trio is the classic way to learn a language by writing the same program three times and feeling the abstraction arrive. The first project directory follows the same instinct: arrays, a favourite number generator, a calculator, a movie project, and the compiled binaries left in place.",
        "The language toolchain is broader than the labels suggest. A complete Helidon distribution with the Netty HTTP2 stack sits alongside the C++ courses, and an IntelliJ project folder contains a Kotlin starter. The pattern across the whole domain is the same: a language is not studied, it is set up to a point where writing something in it is possible.",
        "The honest reading of this domain is that it is a workshop rather than a library. The material is real and the projects are real. What it does not contain is a single large, maintained, original codebase with a public history, which is the thing a programming role is usually hired for.",
    ],
    "highlights": [
        ("C++ stock simulator", "/home/mafuleti/STCEJORP/C++/STOCK_SIMULATOR.cpp"),
        ("C to OOP rewrite pair", "/home/mafuleti/STCEJORP/C++/Stock.cpp"),
        ("Helidon microframework distribution", E["helidon_web"]),
        ("First projects directory", E["first_calc"]),
        ("Machine learning course code", E["ml_practicals"]),
        ("Atlas Learning Engine source archive", E["atlas_zip"]),
    ],
    "learning_path": [
        ("C fundamentals", "Pointers, memory layout and the call boundary, written as exercises rather than read as theory.", E["tp3_c"]),
        ("The same problem three ways", "A stock simulator in procedural C, then in object oriented C, then as a trading expert advisor in a different language entirely.", E["tr_metrics"]),
        ("Systems and embedded C", "The bare metal phase one: a main file and a hand written register header, with no abstraction between code and hardware.", E["bare_main"]),
        ("A compiled managed runtime", "Helidon and Netty HTTP2, which is the first time the domain reaches a production shaped Java stack.", E["helidon_http2"]),
        ("Backend application engineering", "A Laravel modular monolith across four bounded contexts with 165 PHPUnit tests, followed by a hand written PHP and MySQL learning platform.", E["atlas_zip"]),
        ("Polyglot maintenance", "Six languages across the domain, each with its own toolchain already configured on this machine.", E["helidon_dir"]),
    ],
    "careers": ["backend", "embedded", "devops"],
    "decision_tree": {
        "id": "prog-root",
        "title": "Programming entry",
        "description": "Start with language foundations or jump to a specialty based on what you already know.",
        "children": [
            {
                "id": "prog-c-fundamentals",
                "title": "C fundamentals",
                "description": "Pointers, memory layout and the call boundary, written as exercises rather than read as theory.",
                "evidence": E["tp3_c"],
                "hours": 6,
                "difficulty": 2,
                "career": "embedded"
            },
            {
                "id": "prog-three-ways",
                "title": "The same problem three ways",
                "description": "Stock simulator in procedural C, then object oriented C, then a trading expert advisor.",
                "evidence": E["tr_metrics"],
                "hours": 8,
                "difficulty": 3,
                "prereqs": ["prog-c-fundamentals"],
                "career": "backend"
            },
            {
                "id": "prog-systems",
                "title": "Systems and embedded C",
                "description": "Bare metal phase one: a main file and a hand written register header.",
                "evidence": E["bare_main"],
                "hours": 10,
                "difficulty": 4,
                "prereqs": ["prog-c-fundamentals"],
                "career": "embedded"
            },
            {
                "id": "prog-runtime",
                "title": "A compiled managed runtime",
                "description": "Helidon and Netty HTTP2, the first production-shaped Java stack.",
                "evidence": E["helidon_http2"],
                "hours": 8,
                "difficulty": 3,
                "prereqs": ["prog-three-ways"],
                "career": "backend"
            },
            {
                "id": "prog-backend",
                "title": "Backend application engineering",
                "description": "Laravel modular monolith across four bounded contexts with 165 PHPUnit tests.",
                "evidence": E["atlas_zip"],
                "hours": 12,
                "difficulty": 4,
                "prereqs": ["prog-runtime"],
                "career": "backend"
            },
            {
                "id": "prog-polyglot",
                "title": "Polyglot maintenance",
                "description": "Six languages across the domain, each with its own toolchain configured.",
                "evidence": E["helidon_dir"],
                "hours": 6,
                "difficulty": 3,
                "career": "devops"
            },
        ]
    },
},

"blockchain": {
    "narrative": [
        "One hundred and thirty files, one root, 99.6 megabytes. It is the smallest domain by file count and the densest by reading per file. Most of it is document, but not all of it: there are Solidity contracts, JavaScript and text sources, a virtual machine image, a lecture recording, and a shelf of screenshots. The documents were chosen rather than accumulated: the Bitcoin white paper, the Ethereum white paper, a paper on securing the chain, and a shelf of surveys that argue against the technology as often as for it.",
        "The coursework material is complete rather than sampled. The MIT directory holds twenty three recorded sessions, numbered from two through twenty four, which is a full semester of protocol level material, and the Coursera directory holds the specialisation certificate, two course directories, a basic blockchain project submission, the troubleshooting guide, and the environment setup document that accompanies the virtual machine image. Neither course has a completion record beyond the Coursera certificate, which states on its face that it is non-credit and does not verify the learner's identity.",
        "The Solidity project directory is the part that matters for a career and the part that is thinnest. It holds five entries: two cover images, two PDFs and a folder of example scripts. The example scripts are seven Solidity files, and they are the course's own examples rather than original contracts. A blockchain engineer is hired on the strength of contracts that are tested, audited and deployed, and none of those three things appears in the tree.",
        "The survey shelf is more interesting than the code shelf. Post quantum cryptography, electronic voting, blockchain as a service, and bandwidth trading on software defined edge networks are four different arguments about where the technology does and does not belong. The module thirteen lecture on directed acyclic graphs and the video on federated learning are further evidence of an interest in the protocol layer rather than only the application layer.",
    ],
    "highlights": [
        ("Bitcoin white paper", E["bc_bitcoin"]),
        ("Ethereum white paper", E["bc_eth_white"]),
        ("MIT course, 23 recorded sessions", E["bc_mit"]),
        ("Securing the chain", E["bc_secure"]),
        ("Post quantum review", E["bc_postquantum"]),
        ("Electronic voting survey", E["bc_evoting"]),
    ],
    "learning_path": [
        ("Primary sources first", "The Bitcoin and Ethereum white papers, read before any course, because the courses summarise them.", E["bc_eth_white"]),
        ("Protocol layer", "The MIT sessions in order, which is where the consensus arguments actually live.", E["bc_mit"]),
        ("Specialisation and project", "The Coursera directories and the submitted basic blockchain project.", E["bc_project_pdf"]),
        ("Adversarial reading", "The post quantum and electronic voting papers, which are the two cases where the answer is not obviously yes.", E["bc_postquantum"]),
        ("Write and test a contract", "The Solidity project directory, which is where this path stops.", E["bc_solidity"]),
    ],
    "careers": ["blockchain", "backend", "research"],
    "decision_tree": {
        "id": "bc-root",
        "title": "Blockchain entry",
        "description": "Read primary sources before courses, then choose between building contracts and adversarial analysis.",
        "children": [
            {
                "id": "bc-sources",
                "title": "Primary sources first",
                "description": "The Bitcoin and Ethereum white papers, read before any course.",
                "evidence": E["bc_eth_white"],
                "hours": 5,
                "difficulty": 2,
                "career": "research"
            },
            {
                "id": "bc-protocol",
                "title": "Protocol layer",
                "description": "The MIT sessions in order, where the consensus arguments actually live.",
                "evidence": E["bc_mit"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["bc-sources"],
                "career": "research"
            },
            {
                "id": "bc-contract",
                "title": "Write and test a contract",
                "description": "The Solidity project directory, where this path stops.",
                "evidence": E["bc_solidity"],
                "hours": 8,
                "difficulty": 4,
                "prereqs": ["bc-protocol"],
                "career": "blockchain"
            },
            {
                "id": "bc-adversarial",
                "title": "Adversarial reading",
                "description": "Post quantum and electronic voting papers, where the answer is not obviously yes.",
                "evidence": E["bc_postquantum"],
                "hours": 6,
                "difficulty": 3,
                "prereqs": ["bc-protocol"],
                "career": "research"
            },
            {
                "id": "bc-backend",
                "title": "Specialisation and project",
                "description": "The Coursera directories and the submitted basic blockchain project.",
                "evidence": E["bc_project_pdf"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["bc-protocol"],
                "career": "backend"
            },
        ]
    },
},

"cybersecurity": {
    "narrative": [
        "Ninety nine files across three roots, 105.8 megabytes of which most belongs to the GNS3 laboratory. This is the domain with the least reading and the most infrastructure, and that is the correct shape for the work. A security analyst does not need a library of books; they need a lab they can break things in and a recording of what happened when they did.",
        "The lab is real. Ten separate GNS3 topologies cover VLANs, VTP and RIP, each with its own project directory and its own saved configuration. Cisco IOU layer two and layer three appliances are installed, with base startup configurations for an Ethernet switch, a layer two image and a layer three image, which means a topology can be rebuilt from nothing rather than recovered from a half configured box.",
        "The HackerVerse directory holds one Python exploit script and two screenshots of the run. It is the smallest artefact set in the entire map and the clearest example of what the rest of the machine needs: a reproducible script, the observation, and a written explanation of the vulnerability class. The third element is missing.",
        "The credential situation is honest and worth stating plainly. The Cisco Introduction to Cybersecurity knowledge check was completed on 25 October 2026 with a score of 56, which sits in the Beginner band because the pass mark is 60. The only completed vendor credential in the whole security area is Linux Essentials, completed on 14 May 2026. The Cisco Cybersecurity Month thirty day challenge document is on disk with its own score sheet, which is the structured route to closing the gap.",
    ],
    "highlights": [
        ("GNS3 laboratory, ten topologies", E["gns3_projects"]),
        ("Cisco IOU layer 3 appliance", E["gns3_l3"]),
        ("Link discovery packet capture", E["pcap_lldp"]),
        ("HackerVerse exploit script", E["hack_py"]),
        ("Cybersecurity knowledge check, score 56", E["check_cyber"]),
        ("OpenVPN trust anchors", E["cert_openvpn"]),
    ],
    "learning_path": [
        ("Vendor curriculum", "The Cisco Networking Academy module on devices and initial configuration, mirrored locally with its assets.", E["cisco_module1"]),
        ("The thirty day challenge", "The structured Cybersecurity Month document with its own score sheet.", E["cyber_challenge"]),
        ("The knowledge check, retaken", "The first result is 56. The document records the score per module, so the second attempt can be targeted rather than general.", E["check_cyber"]),
        ("Network laboratory", "The GNS3 topologies, which turn the curriculum into something that can be broken.", E["gns3_vlans"]),
        ("Packet analysis", "The link discovery captures and the switch configuration that produced them.", E["pcap_lldp"]),
        ("Reproduce and explain", "The HackerVerse script, written up with its vulnerability class and a safe test target.", E["hack_py"]),
    ],
    "careers": ["cybersecurity", "network-engineer", "linux-systems"],
    "decision_tree": {
        "id": "cs-root",
        "title": "Cybersecurity entry",
        "description": "Vendor curriculum first, then choose between laboratory work, packet analysis, or exploit reproduction.",
        "children": [
            {
                "id": "cs-vendor",
                "title": "Vendor curriculum",
                "description": "Cisco Networking Academy module on devices and initial configuration, mirrored locally.",
                "evidence": E["cisco_module1"],
                "hours": 8,
                "difficulty": 2,
                "career": "network-engineer"
            },
            {
                "id": "cs-challenge",
                "title": "The thirty day challenge",
                "description": "The structured Cybersecurity Month document with its own score sheet.",
                "evidence": E["cyber_challenge"],
                "hours": 6,
                "difficulty": 2,
                "prereqs": ["cs-vendor"],
                "career": "cybersecurity"
            },
            {
                "id": "cs-check",
                "title": "The knowledge check, retaken",
                "description": "First result is 56; target the second attempt using the per-module score sheet.",
                "evidence": E["check_cyber"],
                "hours": 4,
                "difficulty": 2,
                "prereqs": ["cs-challenge"],
                "career": "cybersecurity"
            },
            {
                "id": "cs-lab",
                "title": "Network laboratory",
                "description": "GNS3 topologies that turn the curriculum into something breakable.",
                "evidence": E["gns3_vlans"],
                "hours": 10,
                "difficulty": 4,
                "prereqs": ["cs-vendor"],
                "career": "network-engineer"
            },
            {
                "id": "cs-packet",
                "title": "Packet analysis",
                "description": "Link discovery captures and the switch configuration that produced them.",
                "evidence": E["pcap_lldp"],
                "hours": 6,
                "difficulty": 3,
                "prereqs": ["cs-lab"],
                "career": "network-engineer"
            },
            {
                "id": "cs-reproduce",
                "title": "Reproduce and explain",
                "description": "The HackerVerse script, written up with its vulnerability class and safe test target.",
                "evidence": E["hack_py"],
                "hours": 8,
                "difficulty": 4,
                "prereqs": ["cs-check", "cs-packet"],
                "career": "cybersecurity"
            },
        ]
    },
},

"ai-ml": {
    "narrative": [
        "Twenty four thousand nine hundred and twenty files, 1.47 gigabytes, seven roots, and 552 indexed entries that are actually browsable. The file count comes mostly from two vendored open source trees: the OpenVINO notebook laboratory at 854 files and the Mozilla DeepSpeech repository at 2,235. The remaining 21,716 files belong to the machine learning course tree, which includes a virtual environment and a lock file.",
        "The authored work is the course. A thirty three page machine learning document, an eleven page practicals document, an executed practicals notebook that runs clean end to end, a nine page Python reference sheet and a key file recording the expected output for every exercise. That last artefact is the one that separates a course from a collection of slides: it makes a regression visible rather than arguable.",
        "Computer vision is a second course inside the same tree, with a forty one page document, a fourteen page practicals document, its own executed notebook and a seven page reference sheet, plus three graded series from the IRSI programme. The vision material also reaches into the research area, where the biometrics shelf holds ten papers on face verification, multimodal fusion, discriminant analysis and feature selection.",
        "The application layer is where the ambition exceeds the artefacts. The LANGCHAIN directory holds an assistant, a chatbot manager, a text to SQL bridge, a voice listener, a SQL schema and a packaged meta agent for a Linux captain. The Java deep learning tree under the LLM folder separates the data loader, evaluation, training listener and model configuration into distinct classes and carries its own roadmap. These are real applications written by hand. What none of them has is an evaluation harness, a deployment, or a published result.",
    ],
    "highlights": [
        ("Machine learning course, 33 pages", E["ml_course"]),
        ("Executed practicals notebook", E["ml_practicals"]),
        ("Computer vision course, 41 pages", E["cv_course"]),
        ("OpenVINO notebook laboratory", E["openvino_nb"]),
        ("LangChain application set", E["lc_assistant"]),
        ("Java training pipeline skeleton", E["dl_roadmap"]),
    ],
    "learning_path": [
        ("Foundations", "The course document, read in order, with the derivations rather than only the imports.", E["ml_course"]),
        ("Executed practice", "The practicals notebook, run clean, with every result checked against the recorded key.", E["ml_practicals"]),
        ("Computer vision", "The vision course and its own notebook, plus the three graded series from the programme.", E["cv_course"]),
        ("Inference runtime", "The OpenVINO laboratory, which carries a container recipe and a pipeline skeleton.", E["openvino_nb"]),
        ("Language model applications", "The LangChain set: assistant, chatbot manager, text to SQL bridge, voice listener.", E["lc_chatbot"]),
        ("Compiled deep learning", "The Java tree, whose roadmap is written against a specific course.", E["dl_roadmap"]),
    ],
    "careers": ["ai-ml", "computer-vision", "research"],
    "decision_tree": {
        "id": "ai-root",
        "title": "AI and ML entry",
        "description": "Foundations first, then choose between computer vision, language models, or compiled deep learning.",
        "children": [
            {
                "id": "ai-foundations",
                "title": "Foundations",
                "description": "The course document, read in order, with derivations rather than only imports.",
                "evidence": E["ml_course"],
                "hours": 10,
                "difficulty": 2,
                "career": "research"
            },
            {
                "id": "ai-practice",
                "title": "Executed practice",
                "description": "The practicals notebook, run clean, results checked against the recorded key.",
                "evidence": E["ml_practicals"],
                "hours": 12,
                "difficulty": 3,
                "prereqs": ["ai-foundations"],
                "career": "ai-ml"
            },
            {
                "id": "ai-vision",
                "title": "Computer vision",
                "description": "The vision course and notebook, plus the three graded IRSI series.",
                "evidence": E["cv_course"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["ai-practice"],
                "career": "computer-vision"
            },
            {
                "id": "ai-inference",
                "title": "Inference runtime",
                "description": "The OpenVINO laboratory, with container recipe and pipeline skeleton.",
                "evidence": E["openvino_nb"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["ai-practice"],
                "career": "ai-ml"
            },
            {
                "id": "ai-llm",
                "title": "Language model applications",
                "description": "LangChain set: assistant, chatbot manager, text to SQL bridge, voice listener.",
                "evidence": E["lc_chatbot"],
                "hours": 12,
                "difficulty": 4,
                "prereqs": ["ai-practice"],
                "career": "ai-ml"
            },
            {
                "id": "ai-java",
                "title": "Compiled deep learning",
                "description": "The Java training pipeline with its roadmap against a specific course.",
                "evidence": E["dl_roadmap"],
                "hours": 12,
                "difficulty": 4,
                "prereqs": ["ai-inference"],
                "career": "ai-ml"
            },
        ]
    },
},

"devops": {
    "narrative": [
        "Thirty five thousand five hundred and fifty seven files and nine gigabytes, which makes this the second largest domain by count and the largest by size. Almost all of both figures come from one root: the dotfile directory, which alone holds thirty five thousand three hundred and forty six files and 8.6 gigabytes of machine configuration.",
        "That single number is the most interesting fact in the domain. A working environment maintained over years, kept in configuration rather than in memory, is the highest value artefact here and it is invisible in the file listing until someone counts it. The other three roots are small and purposeful: a DevOps course directory with a Docker reference, a DevOps cheat sheet and eighteen curated language notes; a shell directory with a hundred scripts; and the CPU frequency governor service.",
        "The reference shelf is unusually well chosen. The eighteen notes cover Bash, Git, Linux, Node, Spring, PHP, Python, Java, CSS, HTML5, the HTML5 canvas, LaTeX, Hibernate, MATLAB, .NET, Android and C#. That is not a reading list, it is a shelf for a generalist who needs the language reference faster than a search engine.",
        "The automation that exists is small and real. Three Python scripts build the video curriculum and its demo from source assets. The portfolio has a working Vite build pipeline. The OpenVINO tree carries a Dockerfile, a Jenkinsfile and a continuous integration directory. The gap is scale: nothing here has ever been provisioned, deployed or observed at production scale, and the largest artefact in the domain is a configuration directory rather than an infrastructure description.",
    ],
    "highlights": [
        ("Dotfile environment, 35,346 files", E["hyprland"]),
        ("DevOps cheat sheet", E["devops_cheat"]),
        ("Eighteen language reference notes", E["books_git"]),
        ("CPU frequency governor service", E["cpufreq"]),
        ("Container recipe and pipeline skeleton", E["openvino_docker"]),
        ("Video build pipeline", E["build_cv_py"]),
    ],
    "learning_path": [
        ("The reference shelf", "Eighteen language notes, used as a shelf rather than as a syllabus.", E["books_git"]),
        ("Shell and automation", "The hundred scripts in the bash directory and the CPU governor service.", E["cpufreq"]),
        ("Containers", "The Docker reference, then the real Dockerfile in the OpenVINO tree.", E["docker_pdf"]),
        ("Build pipelines", "The Vite pipeline in the portfolio and the Jenkinsfile in the notebook tree.", E["portfolio_vite"]),
        ("Configuration as code", "The dotfile tree, which is currently maintained by hand and is the largest opportunity in this domain.", E["hyprland"]),
        ("Observability and provisioning", "The two things that do not exist yet and are the plan in the DevOps dossier.", E["devops_cheat"]),
    ],
    "careers": ["devops", "linux-systems", "backend"],
    "decision_tree": {
        "id": "do-root",
        "title": "DevOps entry",
        "description": "Reference shelf first, then containers and pipelines, then infrastructure as code versus observability.",
        "children": [
            {
                "id": "do-shelf",
                "title": "The reference shelf",
                "description": "Eighteen language notes, used as a shelf rather than as a syllabus.",
                "evidence": E["books_git"],
                "hours": 6,
                "difficulty": 1,
                "career": "backend"
            },
            {
                "id": "do-shell",
                "title": "Shell and automation",
                "description": "The hundred scripts in the bash directory and the CPU governor service.",
                "evidence": E["cpufreq"],
                "hours": 8,
                "difficulty": 2,
                "prereqs": ["do-shelf"],
                "career": "linux-systems"
            },
            {
                "id": "do-containers",
                "title": "Containers",
                "description": "The Docker reference, then the real Dockerfile in the OpenVINO tree.",
                "evidence": E["docker_pdf"],
                "hours": 8,
                "difficulty": 3,
                "prereqs": ["do-shell"],
                "career": "devops"
            },
            {
                "id": "do-pipeline",
                "title": "Build pipelines",
                "description": "The Vite pipeline in the portfolio and the Jenkinsfile in the notebook tree.",
                "evidence": E["portfolio_vite"],
                "hours": 8,
                "difficulty": 3,
                "prereqs": ["do-containers"],
                "career": "devops"
            },
            {
                "id": "do-iac",
                "title": "Configuration as code",
                "description": "The dotfile tree, maintained by hand, the largest opportunity in this domain.",
                "evidence": E["hyprland"],
                "hours": 12,
                "difficulty": 4,
                "prereqs": ["do-pipeline"],
                "career": "devops"
            },
            {
                "id": "do-obs",
                "title": "Observability and provisioning",
                "description": "The two things that do not exist yet and are the plan in the DevOps dossier.",
                "evidence": E["devops_cheat"],
                "hours": 10,
                "difficulty": 4,
                "prereqs": ["do-pipeline"],
                "career": "linux-systems"
            },
        ]
    },
},

"mobile-dev": {
    "narrative": [
        "Fourteen thousand two hundred and ten files across three roots, with a little over one gigabyte. The domain divides cleanly into three eras of work: the course directory, the second year course directory, and the Android Studio project folder.",
        "The Android Studio folder is the heart of it. Eleven project directories, among them a calculator, a unit converter, a student grade manager, a student management application with SQLite, a list view project delivered twice as dated archives, a detail activity application, and the Jetpack Compose reply application from the official Google training path. The presence of the training path application matters, because it anchors the Compose model in a canonical example rather than a tutorial reconstruction.",
        "The Kotlin practical course is the assessed part. Two numbered scripts carry the author's name, there is a diagram document for the third exercise, and the course material itself is a PDF. That combination, an exercise, a diagram and a submitted script, is what an academic deliverable looks like.",
        "The project directory holds the strongest idea in the domain and the least finished execution. A knowledge platform schema document sits beside a university attendance report directory, which suggests a design first approach. There is also a clean C source file for a student management system in the same tree, which is a reminder that this domain crosses into systems work. What the domain does not contain is a test, a pipeline or a published application, and those three absences are the gap the mobile dossier names.",
    ],
    "highlights": [
        ("Jetpack Compose training application", E["as_compose"]),
        ("Eleven Android Studio projects", E["as_projects"]),
        ("List view project, dated archive", E["as_zip"]),
        ("Graded Kotlin practical scripts", E["kts_tp2"]),
        ("Practical diagram document", E["kts_diagram"]),
        ("Knowledge platform schema", E["mob_swarm"]),
    ],
    "learning_path": [
        ("The Kotlin language", "The course material and the two graded practical scripts, with the diagram document.", E["mob_kotlin_pdf"]),
        ("The platform", "The Android and Kotlin lesson document and its PDF companion.", E["mob_lesson"]),
        ("Compose", "The official training path reply application, which anchors the mental model.", E["as_compose"]),
        ("Applied projects", "The calculator, unit converter, grade manager, list view and detail activity applications.", E["as_listview"]),
        ("Architecture before code", "The knowledge platform schema and the university attendance report.", E["mob_swarm"]),
        ("Delivery", "The dated archives and the submission packages, which are the shape of work handed to a marker.", E["mob_zip"]),
    ],
    "careers": ["mobile", "frontend", "backend"],
    "decision_tree": {
        "id": "mob-root",
        "title": "Mobile development entry",
        "description": "Kotlin language first, then Compose, then applied projects, then architecture versus delivery.",
        "children": [
            {
                "id": "mob-kotlin",
                "title": "The Kotlin language",
                "description": "Course material and the two graded practical scripts, with the diagram document.",
                "evidence": E["mob_kotlin_pdf"],
                "hours": 8,
                "difficulty": 2,
                "career": "mobile"
            },
            {
                "id": "mob-platform",
                "title": "The platform",
                "description": "The Android and Kotlin lesson document and its PDF companion.",
                "evidence": E["mob_lesson"],
                "hours": 6,
                "difficulty": 2,
                "prereqs": ["mob-kotlin"],
                "career": "mobile"
            },
            {
                "id": "mob-compose",
                "title": "Compose",
                "description": "The official training path reply application, anchoring the mental model.",
                "evidence": E["as_compose"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["mob-platform"],
                "career": "mobile"
            },
            {
                "id": "mob-projects",
                "title": "Applied projects",
                "description": "Calculator, unit converter, grade manager, list view and detail activity applications.",
                "evidence": E["as_listview"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["mob-compose"],
                "career": "frontend"
            },
            {
                "id": "mob-arch",
                "title": "Architecture before code",
                "description": "Knowledge platform schema and university attendance report.",
                "evidence": E["mob_swarm"],
                "hours": 8,
                "difficulty": 4,
                "prereqs": ["mob-projects"],
                "career": "backend"
            },
            {
                "id": "mob-delivery",
                "title": "Delivery",
                "description": "Dated archives and submission packages, the shape of work handed to a marker.",
                "evidence": E["mob_zip"],
                "hours": 6,
                "difficulty": 3,
                "prereqs": ["mob-projects"],
                "career": "mobile"
            },
        ]
    },
},

"web-dev": {
    "narrative": [
        "Two thousand two hundred and twenty one files, 0.77 gigabytes. Two thousand and thirty two of those files are the editor configuration directory, which is not web work at all, so the real web content is the 182 files in the third year front end course directory and the seven presentation templates.",
        "That course directory is the most complete academic deliverable set in the entire map. Six assignments, each delivered in three formats: a rendered HTML document, a PDF, and a LaTeX source. The LaTeX source matters. It means the document is versionable and diffable rather than a final artefact thrown over a wall, and it is the reason the work reads as engineering rather than coursework.",
        "The progression is visible. Assignment one builds a static page and a curriculum page. Assignment two is a migration to Bootstrap, which forces a component model onto the student. Assignment three and beyond work through the portfolio and the project directories, and the personal portfolio built there is still on disk at fifteen kilobytes with its own stylesheet.",
        "The professional web work on this machine lives outside this domain. The portfolio at the Stage directory uses Vite and Tailwind CSS version 4 with component injection and a Mermaid and Prism toolchain, and the Atlas Learning Engine carries its own monolithic design system on CSS custom properties and Alpine.js with a rule against inline utility classes and a service worker for offline support. The reference shelf for CSS, HTML5, the canvas and JavaScript sits in the DevOps books directory.",
    ],
    "highlights": [
        ("Assignment reports in HTML, PDF and LaTeX", E["web_tp1_tex"]),
        ("Bootstrap migration practical", E["web_bootstrap"]),
        ("Personal portfolio application", E["web_portfolio"]),
        ("Professional portfolio build pipeline", E["portfolio_vite"]),
        ("HTML and CSS reference notes", E["books_css"]),
        ("Presentation template set", E["pptx_templates"]),
    ],
    "learning_path": [
        ("HTML and CSS from scratch", "Assignment one, with the report written in three formats.", E["web_tp1_html"]),
        ("Component systems", "The Bootstrap migration practical, which is the point where the student must give up hand written layout.", E["web_tp2_pdf"]),
        ("A personal application", "The portfolio application and its stylesheet, through to assignment six.", E["web_portfolio"]),
        ("Build tooling", "The professional portfolio pipeline: Vite, Tailwind version 4, component injection.", E["portfolio_vite"]),
        ("Design systems", "The Atlas engine's rule that all styles live in CSS files and no inline utility classes appear in templates.", E["atlas_report"]),
        ("Offline and progressive enhancement", "The service worker and background sync in the Atlas archive.", E["atlas_zip"]),
    ],
    "careers": ["frontend", "mobile", "backend"],
    "decision_tree": {
        "id": "web-root",
        "title": "Web development entry",
        "description": "HTML and CSS from scratch, then component systems, then a personal application, then build tooling or design systems.",
        "children": [
            {
                "id": "web-html",
                "title": "HTML and CSS from scratch",
                "description": "Assignment one, with the report written in HTML, PDF and LaTeX.",
                "evidence": E["web_tp1_html"],
                "hours": 8,
                "difficulty": 1,
                "career": "frontend"
            },
            {
                "id": "web-components",
                "title": "Component systems",
                "description": "The Bootstrap migration practical, where hand written layout must give way to components.",
                "evidence": E["web_tp2_pdf"],
                "hours": 8,
                "difficulty": 2,
                "prereqs": ["web-html"],
                "career": "frontend"
            },
            {
                "id": "web-app",
                "title": "A personal application",
                "description": "The portfolio application and its stylesheet, through to assignment six.",
                "evidence": E["web_portfolio"],
                "hours": 12,
                "difficulty": 3,
                "prereqs": ["web-components"],
                "career": "mobile"
            },
            {
                "id": "web-build",
                "title": "Build tooling",
                "description": "The professional portfolio pipeline: Vite, Tailwind version 4, component injection.",
                "evidence": E["portfolio_vite"],
                "hours": 8,
                "difficulty": 3,
                "prereqs": ["web-app"],
                "career": "frontend"
            },
            {
                "id": "web-design",
                "title": "Design systems",
                "description": "The Atlas engine rule: all styles in CSS files, no inline utility classes.",
                "evidence": E["atlas_report"],
                "hours": 8,
                "difficulty": 3,
                "prereqs": ["web-app"],
                "career": "backend"
            },
            {
                "id": "web-offline",
                "title": "Offline and progressive enhancement",
                "description": "The service worker and background sync in the Atlas archive.",
                "evidence": E["atlas_zip"],
                "hours": 10,
                "difficulty": 4,
                "prereqs": ["web-build"],
                "career": "frontend"
            },
        ]
    },
},

"linux-os": {
    "narrative": [
        "Nineteen thousand and thirty nine files and 1.93 gigabytes across four roots. As with DevOps, one root dominates: the desktop environment configuration at eighteen thousand five hundred and forty seven files and 1.5 gigabytes. The remaining three roots are the real systems content and are small.",
        "The operating systems course tree is the substantive part. It carries the standard texts, the Unix programming environment, the internals and design principles volume, and the course from zero to one. Below those sit three laboratories that were actually run: a thread directory with twenty five entries including synchronisation exercises with their solutions, a practical directory with the C sources and the compiled executables side by side, and a university work directory holding the graded assignments with their model answers.",
        "The reading ladder in the embedded project makes the intended order explicit. It is numbered from foundation C through hardware, operating systems theory, safety and security, and advanced reference. Having the order written into the directory structure is a habit worth keeping, because it removes the daily question of what to read next.",
        "The desktop configuration tree deserves its own sentence. Eighteen thousand files is a working environment maintained over time, and the contrast with the hundred files of the laboratory is instructive: the environment is large because it accumulated, the laboratory is small because it was designed. The completed Cisco Linux Essentials credential from 14 May 2026 is the formal recognition that the fundamentals are in place.",
    ],
    "highlights": [
        ("Thread laboratory, 25 entries", E["thread_dir"]),
        ("Operating systems reference books", E["os_book"]),
        ("Unix programming environment", E["os_unix_env"]),
        ("Desktop environment configuration", E["hyprland"]),
        ("CPU frequency governor service", E["cpufreq"]),
        ("Cisco Linux Essentials certificate", E["cert_linux"]),
    ],
    "learning_path": [
        ("Operating systems theory", "The course books and the from zero to one text.", E["os_zero_one"]),
        ("Unix programming", "The Unix programming environment and the systems programming book.", E["os_unix_env"]),
        ("Concurrency laboratory", "The thread exercises, run and compiled, with their solutions available.", E["thread_c"]),
        ("C practicals", "The operating systems practical directory, with the sources and the binaries together.", E["tp3_c"]),
        ("Bare metal", "The phase one STM32 work: a main file and a register header.", E["bare_main"]),
        ("Operating the real machine", "The eighteen thousand file desktop environment and the governor service.", E["cpufreq"]),
    ],
    "careers": ["linux-systems", "embedded", "devops"],
    "decision_tree": {
        "id": "os-root",
        "title": "Linux and OS entry",
        "description": "Operating systems theory first, then Unix programming and concurrency, then bare metal or operating the real machine.",
        "children": [
            {
                "id": "os-theory",
                "title": "Operating systems theory",
                "description": "The course books and the from zero to one text.",
                "evidence": E["os_zero_one"],
                "hours": 10,
                "difficulty": 2,
                "career": "linux-systems"
            },
            {
                "id": "os-unix",
                "title": "Unix programming",
                "description": "The Unix programming environment and the systems programming book.",
                "evidence": E["os_unix_env"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["os-theory"],
                "career": "linux-systems"
            },
            {
                "id": "os-concurrency",
                "title": "Concurrency laboratory",
                "description": "The thread exercises, run and compiled, with solutions available.",
                "evidence": E["thread_c"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["os-unix"],
                "career": "linux-systems"
            },
            {
                "id": "os-c",
                "title": "C practicals",
                "description": "The operating systems practical directory, sources and binaries together.",
                "evidence": E["tp3_c"],
                "hours": 8,
                "difficulty": 2,
                "prereqs": ["os-concurrency"],
                "career": "embedded"
            },
            {
                "id": "os-bare",
                "title": "Bare metal",
                "description": "Phase one STM32 work: a main file and a register header.",
                "evidence": E["bare_main"],
                "hours": 12,
                "difficulty": 5,
                "prereqs": ["os-c"],
                "career": "embedded"
            },
            {
                "id": "os-operate",
                "title": "Operating the real machine",
                "description": "The eighteen thousand file desktop environment and the governor service.",
                "evidence": E["cpufreq"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["os-concurrency"],
                "career": "devops"
            },
        ]
    },
},

"networking": {
    "narrative": [
        "Two hundred and eighty eight files, 0.34 gigabytes, three roots, and two of the three roots are the same physical directory viewed from different angles. The GNS3 laboratory is the largest single artefact here at 105.6 megabytes, and it appears once under networking and once under cybersecurity because it genuinely serves both.",
        "The curriculum side is substantial. The Cisco Networking Academy module on devices and initial configuration is mirrored locally with all of its assets, so the theory and the activity live together. The CCNA reference is a sixty four megabyte document. The course directory also holds the Cybersecurity Month challenge and the Introduction to Cybersecurity knowledge check with its recorded score.",
        "The second year networking directory is where the applied work lives: the lecture notes, the Tanenbaum text, the routing reference, and the practical reports, including one signed by the author for the second practical. The project directory holds the network design work, and the practical two and three directories hold the configurations and captures.",
        "What makes this domain strong is the combination of theory and infrastructure. There is a complete virtual laboratory with vendor images and saved topologies, a packet tracer activity set, and a signed report for the same practical. What is missing is equally specific: no OSPF topology, no IPv6 addressing, no automation of any kind, and no monitoring. Every one of those is a named gap in the network engineer dossier.",
    ],
    "highlights": [
        ("Cisco Networking Academy module", E["cisco_module1"]),
        ("CCNA reference, 64 megabytes", E["ccna_pdf"]),
        ("GNS3 topologies and configurations", E["gns3_projects"]),
        ("Signed practical report", E["net_tp2"]),
        ("Tanenbaum Computer Networks", E["tanenbaum"]),
        ("Packet Tracer activity set", E["pt_basic"]),
    ],
    "learning_path": [
        ("Vendor curriculum", "The Networking Academy module on devices and initial configuration, mirrored locally.", E["cisco_module1"]),
        ("Reference", "The CCNA material and Tanenbaum, read in parallel rather than sequentially.", E["ccna_pdf"]),
        ("Virtual laboratory", "The GNS3 topologies: VLANs, then VTP, then RIP, each with its own configuration.", E["gns3_vlans"]),
        ("Packet tracer practicals", "The activity set: basic connectivity, logical and physical exploration, and the IOS show commands.", E["pt_basic"]),
        ("Applied reports", "The signed practical documents for the second year networking course.", E["net_tp2"]),
        ("The gaps, in order", "OSPF, then IPv6, then automation, then monitoring, then the certification.", E["net_project"]),
    ],
    "careers": ["network-engineer", "cybersecurity", "devops"],
    "decision_tree": {
        "id": "net-root",
        "title": "Networking entry",
        "description": "Vendor curriculum first, then virtual laboratory and packet tracer, then applied reports and named gaps.",
        "children": [
            {
                "id": "net-vendor",
                "title": "Vendor curriculum",
                "description": "The Networking Academy module on devices and initial configuration, mirrored locally.",
                "evidence": E["cisco_module1"],
                "hours": 10,
                "difficulty": 2,
                "career": "network-engineer"
            },
            {
                "id": "net-reference",
                "title": "Reference",
                "description": "The CCNA material and Tanenbaum, read in parallel rather than sequentially.",
                "evidence": E["ccna_pdf"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["net-vendor"],
                "career": "network-engineer"
            },
            {
                "id": "net-lab",
                "title": "Virtual laboratory",
                "description": "GNS3 topologies: VLANs, then VTP, then RIP, each with its own configuration.",
                "evidence": E["gns3_vlans"],
                "hours": 12,
                "difficulty": 4,
                "prereqs": ["net-reference"],
                "career": "network-engineer"
            },
            {
                "id": "net-packet",
                "title": "Packet tracer practicals",
                "description": "The activity set: basic connectivity, logical and physical exploration, IOS show commands.",
                "evidence": E["pt_basic"],
                "hours": 8,
                "difficulty": 3,
                "prereqs": ["net-lab"],
                "career": "network-engineer"
            },
            {
                "id": "net-reports",
                "title": "Applied reports",
                "description": "The signed practical documents for the second year networking course.",
                "evidence": E["net_tp2"],
                "hours": 6,
                "difficulty": 2,
                "prereqs": ["net-packet"],
                "career": "cybersecurity"
            },
            {
                "id": "net-gaps",
                "title": "The gaps, in order",
                "description": "OSPF, then IPv6, then automation, then monitoring, then certification.",
                "evidence": E["net_project"],
                "hours": 12,
                "difficulty": 4,
                "prereqs": ["net-reports"],
                "career": "devops"
            },
        ]
    },
},

"data-sql": {
    "narrative": [
        "Five hundred and forty four files and 1.65 gigabytes across five roots. Two of those roots are the same project under two capitalisations, which is a small lesson about case sensitive filesystems that costs an afternoon.",
        "The SQL curriculum is the centre of the domain and it is genuinely complete: twenty numbered directories running from basic insertion through filtering, ordering, aggregate functions, grouping, two join modules, data modification, constraints, date and time functions, string manipulation, two window function modules, common table expressions, subqueries, case statements, performance and indexing, transactions and concurrency, and complex scenario modelling. The last three modules are the ones that matter, and they are the ones a student is most likely to skip.",
        "The reference shelf sits alongside it: the MySQL notes for professionals, a question and answer compendium, and the data analysis course. A saved database session file records the connection that was actually used, which is the difference between a course that was taken and one that was read.",
        "The numerical analysis project carries a real dataset with a SQL export alongside it, and the datasets directory holds a two megabyte chatbot log. The bot log is interesting: it is genuine behavioural data from a conversational system, and nothing on this machine analyses it. The domain has the raw material and the curriculum, but no published analysis and no dashboard, which is exactly the gap the data analyst dossier names.",
    ],
    "highlights": [
        ("Twenty module SQL curriculum", E["sql_curriculum"]),
        ("Indexing and performance module", E["sql_indexing"]),
        ("Transactions and concurrency module", E["sql_concurrency"]),
        ("MySQL professional notes", E["sql_notes"]),
        ("Numerical analysis dataset with SQL export", E["ela_sql"]),
        ("Chatbot behavioural log", E["chatbot_log"]),
    ],
    "learning_path": [
        ("Query fundamentals", "The first four modules: insertion, retrieval, filtering, ordering and limiting.", E["sql_curriculum"]),
        ("Aggregation and grouping", "The aggregate and grouping modules, then both join modules.", E["sql_notes"]),
        ("Analytic SQL", "The two window function modules and the common table expression module.", E["sql_qa"]),
        ("Performance", "The indexing module, applied to the numerical dataset with execution plans captured before and after.", E["sql_indexing"]),
        ("Concurrency", "The transactions module, with a lost update reproduced and then fixed.", E["sql_concurrency"]),
        ("Scenario modelling", "The final module, answered with a written conclusion and the query published beside it.", E["sql_scenario"]),
    ],
    "careers": ["data", "ai-ml", "backend"],
    "decision_tree": {
        "id": "sql-root",
        "title": "Data and SQL entry",
        "description": "Query fundamentals first, then aggregation and analytic SQL, then performance versus concurrency versus scenario modelling.",
        "children": [
            {
                "id": "sql-queries",
                "title": "Query fundamentals",
                "description": "The first four modules: insertion, retrieval, filtering, ordering and limiting.",
                "evidence": E["sql_curriculum"],
                "hours": 10,
                "difficulty": 2,
                "career": "data"
            },
            {
                "id": "sql-agg",
                "title": "Aggregation and grouping",
                "description": "The aggregate and grouping modules, then both join modules.",
                "evidence": E["sql_notes"],
                "hours": 8,
                "difficulty": 2,
                "prereqs": ["sql-queries"],
                "career": "data"
            },
            {
                "id": "sql-analytic",
                "title": "Analytic SQL",
                "description": "The two window function modules and the common table expression module.",
                "evidence": E["sql_qa"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["sql-agg"],
                "career": "backend"
            },
            {
                "id": "sql-perf",
                "title": "Performance",
                "description": "The indexing module, applied to the numerical dataset with execution plans.",
                "evidence": E["sql_indexing"],
                "hours": 10,
                "difficulty": 4,
                "prereqs": ["sql-analytic"],
                "career": "data"
            },
            {
                "id": "sql-concur",
                "title": "Concurrency",
                "description": "The transactions module, with a lost update reproduced and then fixed.",
                "evidence": E["sql_concurrency"],
                "hours": 10,
                "difficulty": 4,
                "prereqs": ["sql-analytic"],
                "career": "backend"
            },
            {
                "id": "sql-scenario",
                "title": "Scenario modelling",
                "description": "The final module, answered with a written conclusion and the query published beside it.",
                "evidence": E["sql_scenario"],
                "hours": 10,
                "difficulty": 4,
                "prereqs": ["sql-perf", "sql-concur"],
                "career": "ai-ml"
            },
        ]
    },
},

"research": {
    "narrative": [
        "One thousand seven hundred and twenty six files and 3.05 gigabytes across six roots. The reading volume is high: the journals directory alone holds forty one entries, including the 2026 issues of IEEE Spectrum at thirty to eighty megabytes each, and the two learning directories hold several hundred more.",
        "The IEEE directory is the institutional anchor. It contains the student member certificate, valid through December 2026, and two shelves of ten papers each. One shelf is biometrics: face verification, multimodal fusion, discriminant analysis, feature selection and infrared recognition. The other is computer, network and software design, ranging from microprocessor design to network availability metrics.",
        "The research project is where the authorship sits. The hackathon tree for the AISEC summit holds the EdgeGuard master specification at version three, an IEEE Computer Society emerging technology grant proposal, five LaTeX research documents including a loophole analysis and an integrated mapping analysis, three papers, and a planning set. The specification describes EdgeGuard as a distributed constraint compiler that enforces privacy as a physical and mathematical invariant across an AIoT stack, and the accompanying documents attack that design before a reviewer does.",
        "The honest reading is that this is a well organised research programme that has not yet produced an external result. The grant proposal still contains placeholders where the membership number and affiliation belong. There is no submitted paper, no review, no experiment with a baseline and a metric, and no collaboration on disk. The reading is deeper than the evidence, and the dossier is built to close that in the other direction.",
    ],
    "highlights": [
        ("EdgeGuard master specification, version 3", E["eg_spec"]),
        ("IEEE Computer Society grant proposal", E["eg_grant"]),
        ("Loophole analysis", E["eg_loophole"]),
        ("Biometric recognition shelf, ten papers", E["ieee_bio"]),
        ("IEEE Student Member certificate", E["cert_ieee"]),
        ("Zero trust framework for foundational AI", E["zero_trust"]),
    ],
    "learning_path": [
        ("Affiliation and access", "The student member certificate and the chapter structure behind it.", E["cert_ieee"]),
        ("Field reading", "The two IEEE shelves: biometrics, then computer, network and software design.", E["ieee_bio"]),
        ("Specification", "The EdgeGuard master specification, written before any implementation.", E["eg_spec"]),
        ("Self attack", "The loophole analysis and the integrated mapping analysis.", E["eg_loophole"]),
        ("External validation", "The grant proposal, filled in and submitted, then the paper.", E["eg_grant"]),
        ("Measurement", "One falsifiable claim and the smallest experiment that could break it.", E["research_plan"]),
    ],
    "careers": ["research", "ai-ml", "embedded"],
    "decision_tree": {
        "id": "res-root",
        "title": "Research entry",
        "description": "Affiliation and access first, then field reading, then specification and self-attack, then external validation.",
        "children": [
            {
                "id": "res-affiliation",
                "title": "Affiliation and access",
                "description": "The student member certificate and the chapter structure behind it.",
                "evidence": E["cert_ieee"],
                "hours": 4,
                "difficulty": 1,
                "career": "research"
            },
            {
                "id": "res-reading",
                "title": "Field reading",
                "description": "The two IEEE shelves: biometrics, then computer, network and software design.",
                "evidence": E["ieee_bio"],
                "hours": 10,
                "difficulty": 2,
                "prereqs": ["res-affiliation"],
                "career": "research"
            },
            {
                "id": "res-spec",
                "title": "Specification",
                "description": "The EdgeGuard master specification, written before any implementation.",
                "evidence": E["eg_spec"],
                "hours": 12,
                "difficulty": 4,
                "prereqs": ["res-reading"],
                "career": "embedded"
            },
            {
                "id": "res-attack",
                "title": "Self attack",
                "description": "The loophole analysis and the integrated mapping analysis.",
                "evidence": E["eg_loophole"],
                "hours": 10,
                "difficulty": 4,
                "prereqs": ["res-spec"],
                "career": "research"
            },
            {
                "id": "res-grant",
                "title": "External validation",
                "description": "The grant proposal, filled in and submitted, then the paper.",
                "evidence": E["eg_grant"],
                "hours": 15,
                "difficulty": 5,
                "prereqs": ["res-attack"],
                "career": "research"
            },
            {
                "id": "res-measure",
                "title": "Measurement",
                "description": "One falsifiable claim and the smallest experiment that could break it.",
                "evidence": E["research_plan"],
                "hours": 10,
                "difficulty": 5,
                "prereqs": ["res-grant"],
                "career": "ai-ml"
            },
        ]
    },
},

"projects": {
    "narrative": [
        "Five thousand one hundred and twelve files across six roots, and this is the only domain whose contents are not primarily technical coursework. It holds the internship delivery folder, the professional portfolio, the trading system, the student association archive, and two MetaTrader trees.",
        "The Stage directory is the professional centre of the machine. It holds the resume in both LaTeX and Markdown draft form, the internship applications plan with three tiers and named target organisations, the Morocco internship roadmap with tailored letters, the clean source archive of the Atlas Learning Engine, the forty eight page engineering report, a one minute fifty eight second demonstration video, a one hundred and forty five megabyte walkthrough recording, a portfolio built with Vite and Tailwind, and the scripts that generate the video curriculum from source.",
        "The delivery checklist in that folder is worth reading as a document. It lists exactly what to send, what not to send, that the GitHub link returns 404 from a logged out browser, and that the formal internship report source has no compiled PDF and references missing figures. That is engineering honesty applied to a communication problem, and it is why the internship dossier here treats the compiled report as the deliverable rather than the LaTeX source.",
        "The trading system is the largest independent body of work. The MetaTrader tree holds twenty three expert advisors, seventeen indicators, eleven scripts, four hundred and sixty five include headers, a thirty five kilobyte manifest, a twelve role agent research pipeline with a claims ledger, and seven dated research lessons from the thirteenth of November 2026. The separate trading directory holds eight expert advisors in source form. The association archive adds another fifty nine files of governance documents. What is absent across all of it is any measured result: no backtest report, no equity curve, no performance statistics, no broker statement.",
    ],
    "highlights": [
        ("Atlas Learning Engine, clean source archive", E["atlas_zip"]),
        ("48 page engineering report", E["atlas_report"]),
        ("Internship applications plan, three tiers", E["apps_md"]),
        ("MetaTrader system, 35 kB manifest", E["mq_manifest"]),
        ("Dated trading research lessons", E["mq_lesson4"]),
        ("Video curriculum build scripts", E["make_cv_cards"]),
    ],
    "learning_path": [
        ("Identity and positioning", "The resume draft and the applications plan, which define three deliberate paths.", E["resume_draft"]),
        ("The flagship project", "The Atlas Learning Engine: source archive, engineering report and demonstration video.", E["atlas_report"]),
        ("Delivery discipline", "The checklist, which decides what is actually sent and what is not.", E["atlas_zip"]),
        ("Independent system", "The MetaTrader tree: manifest, research log, agent pipeline, lessons.", E["mq_manifest"]),
        ("Presentation", "The video curriculum build scripts and the generated cards.", E["make_cv_cards"]),
        ("Measurement", "A backtest with costs and an out of sample split, which is what is missing.", E["mq_dashboard"]),
    ],
    "careers": ["quant-trading", "backend", "research"],
    "decision_tree": {
        "id": "proj-root",
        "title": "Projects entry",
        "description": "Identity and positioning first, then the flagship project, then delivery discipline, then independent systems.",
        "children": [
            {
                "id": "proj-identity",
                "title": "Identity and positioning",
                "description": "The resume draft and the applications plan, which define three deliberate paths.",
                "evidence": E["resume_draft"],
                "hours": 6,
                "difficulty": 2,
                "career": "research"
            },
            {
                "id": "proj-atlas",
                "title": "The flagship project",
                "description": "The Atlas Learning Engine: source archive, engineering report and demonstration video.",
                "evidence": E["atlas_report"],
                "hours": 15,
                "difficulty": 4,
                "prereqs": ["proj-identity"],
                "career": "backend"
            },
            {
                "id": "proj-delivery",
                "title": "Delivery discipline",
                "description": "The checklist, which decides what is actually sent and what is not.",
                "evidence": E["atlas_zip"],
                "hours": 8,
                "difficulty": 3,
                "prereqs": ["proj-atlas"],
                "career": "backend"
            },
            {
                "id": "proj-mt",
                "title": "Independent system",
                "description": "The MetaTrader tree: manifest, research log, agent pipeline, lessons.",
                "evidence": E["mq_manifest"],
                "hours": 15,
                "difficulty": 5,
                "prereqs": ["proj-delivery"],
                "career": "quant-trading"
            },
            {
                "id": "proj-presentation",
                "title": "Presentation",
                "description": "The video curriculum build scripts and the generated cards.",
                "evidence": E["make_cv_cards"],
                "hours": 10,
                "difficulty": 3,
                "prereqs": ["proj-mt"],
                "career": "backend"
            },
            {
                "id": "proj-measurement",
                "title": "Measurement",
                "description": "A backtest with costs and an out of sample split, what is still missing.",
                "evidence": E["mq_dashboard"],
                "hours": 12,
                "difficulty": 5,
                "prereqs": ["proj-mt"],
                "career": "quant-trading"
            },
        ]
    },
},

}

# Domain key -> career dossier slugs, used for the hub cross references.
DOMAIN_CAREERS = {k: v["careers"] for k, v in DOMAINS.items()}
