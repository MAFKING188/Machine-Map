"""Machine Map — site level content: identity, methodology and page registry."""

from content import E

SITE = {
    "title": "Machine Map",
    "tagline": "A deep field index of one machine",
    "owner": "Mafuleti Luwi",
    "scan_date": "23 November 2026",
}

# --------------------------------------------------------------------------
# The connective prose on the landing page. It explains how to read the site
# and introduces no figure that the scan does not already produce.
# --------------------------------------------------------------------------

HOME_PROSE = [
    ("What this is",
     "Machine Map is a scan of one filesystem, rebuilt from the directory tree itself. "
     "The script walks the tree, counts what it finds and writes the result out as a "
     "static index. Every figure on this site is produced by that scan. Nothing here "
     "is typed by hand, and nothing here is an estimate."),
    ("How to read the plate",
     "The plate at the top is the map in one view. Each body is a technical domain. "
     "The disc is sized by how many files the domain holds, the halo by how many bytes "
     "those files take, and the line between two bodies is a root folder that both "
     "domains browse. Hover a body to isolate it and the readout names it. Click to "
     "open the domain, where the years, the roots and the full explorer live."),
    ("How to read a dossier",
     "The career dossiers read requirement by requirement. Every row carries a state and, "
     "where one exists, the path on this machine that proves it. A gap is not a failure; "
     "it is a plain statement of what is not there yet. A credential is only published as "
     "held when a document for it exists on disk."),
]

# --------------------------------------------------------------------------
# The connective prose on the career atlas. It explains the instruments of the
# page and introduces no figure that the scan does not already produce.
# --------------------------------------------------------------------------

CAREERS_PROSE = [
    ("What this atlas is",
     "The Career Atlas holds one dossier for each of fourteen roles. Every dossier is "
     "computed from the same filesystem scan that produced the domain pages, so a row "
     "in an evidence matrix and a file in the explorer are two views of one index. "
     "The atlas does not rank the roles against each other. It publishes, for each "
     "role, exactly what is on this machine and exactly what is not."),
    ("How to read the group instruments",
     "Each band opens with one gauge drawn over the requirement rows of every role in "
     "that group, pooled, with the number of roles and the number of pooled "
     "requirements printed beside it. A gauge is a count of evidence, not a forecast. "
     "Two roles can sit in one group and reach different states on the same "
     "requirement."),
    ("How to read a row",
     "A row in the evidence matrix carries a state, the paths that prove it, what is "
     "missing and how to close the gap. The twelve week plan below the matrix names a "
     "deliverable for every checkpoint, so a plan can be checked against the machine "
     "rather than taken on trust."),
]

# --------------------------------------------------------------------------
# The operator page.
# --------------------------------------------------------------------------

OPERATOR = {
    "name": "Mafuleti Luwi",
    "role": "Deterministic Systems Architect",
    "programme": "Engineering cycle in Computer Networks and Information Systems",
    "institution": "Faculty of Sciences and Techniques, Cadi Ayyad University, Marrakech",
    "year": "Second year, academic year 2026 and 2027",
    "location": "Marrakech, Morocco",
    "languages": [
        ("Arabic", "Native"),
        ("French", "Professional, bilingual academic use"),
        ("English", "Professional, technical use"),
    ],
    "contact": [
        ("University email", "m.luwi0049@uca.ac.ma", "mailto:m.luwi0049@uca.ac.ma"),
        ("GitHub", "github.com/mafuleti", "https://github.com/mafuleti"),
        ("LinkedIn", "linkedin.com/in/luwi-mafuleti", "https://linkedin.com/in/luwi-mafuleti"),
    ],
    "statement": [
        "This machine holds the working record of a second year engineering student in computer networks and information systems, in Marrakech, in the academic year 2026 and 2027. It contains course material, laboratories, original projects, a professional portfolio, an internship delivery folder and two independent systems built outside any course.",
        "The map exists because the material is too large to hold in one head and too varied to describe in a sentence. A 33 page machine learning course sits next to a Kubernetes-free ten topology network laboratory, next to a trading system with its own research log, next to a forty eight page engineering report on a learning management system. The domains share root folders, and that sharing is itself information: the Atlas Learning Engine and the machine learning course both live under CYCLE, and the GNS3 laboratory genuinely belongs to both networking and cybersecurity.",
        "Every machine total on this site was produced by scanning the filesystem. Every project figure and every credential was taken from a named file that was opened and read. Every gap is published alongside every strength, because a dossier that shows only strengths is a brochure rather than an assessment.",
    ],
    "credentials": [
        {"name": "Cisco Linux Essentials", "issuer": "Cisco Networking Academy",
         "detail": "Awarded to MAFULETI LUWI for successfully completing the Linux Essentials course. Completion date 14 May 2026. Certificate id b7598810-5b20-4f1a-8e2d-003126009164.",
         "state": "held", "file": E["cert_linux"]},
        {"name": "IEEE Student Member", "issuer": "Institute of Electrical and Electronics Engineers",
         "detail": "Recognised as a Student Member in good standing through December 2026, denoting a personal and professional commitment to the advancement of technology.",
         "state": "held", "file": E["cert_ieee"]},
        {"name": "MathWorks MATLAB Onramp", "issuer": "MathWorks",
         "detail": "Course completion certificate for 100 percent of the self paced training course, dated 8 September 2023.",
         "state": "held", "file": E["cert_matlab"]},
        {"name": "Cisco Introduction to Cybersecurity", "issuer": "Cisco Networking Academy",
         "detail": "My Knowledge Check completed on 25 October 2026 with a total score of 56. The achievement bands are Beginner below 60, Intermediate at 60, Advanced at 80 and Mastered at 90, so this result is in the Beginner band and is published as such.",
         "state": "in progress", "file": E["check_cyber"]},
        {"name": "DEUST MIP", "issuer": "Universite Hassan II, Casablanca",
         "detail": "Attestation de reussite, diplome d etudes universitaires en sciences et techniques, issued in 2025.",
         "state": "held", "file": E["attest_deust"]},
        {"name": "School Certificate", "issuer": "Examinations Council of Zambia",
         "detail": "Secondary school leaving certificate, candidate number 1760400035.",
         "state": "held", "file": E["cert_school"]},
    ],
    "timeline": [
        ("2023", "MathWorks MATLAB Onramp completed, 8 September.", E["cert_matlab"]),
        ("2025", "DEUST MIP attested by Universite Hassan II, Casablanca.", E["attest_deust"]),
        ("2026", "Cisco Linux Essentials completed, 14 May.", E["cert_linux"]),
        ("2026", "IEEE Student Member recognised in good standing through December 2026.", E["cert_ieee"]),
        ("2026", "The Atlas Learning Engine delivered with a forty eight page engineering report and a clean source archive, 1 August.", E["atlas_report"]),
        ("2026", "Cisco Introduction to Cybersecurity knowledge check completed, 25 October, score 56.", E["check_cyber"]),
        ("2026", "The MetaTrader research log begins. Seven lessons are dated 13 November 2026.", E["mq_research"]),
    ],
    "delivered": [
        ("Atlas Learning Engine, EDUCORE LMS 2.0", "Laravel 13 modular monolith across four bounded contexts. The engineering report records 165 PHPUnit tests with 586 assertions, 25 frontend tests, 41 database tables across four modules, 17 service classes, six broadcast channels, six sequential recommendation strategies and 291 commits on main. The clean source archive ships with it.", E["atlas_report"]),
        ("Machine learning course and practicals", "A 33 page course document, an 11 page practicals document, an executed practicals notebook that runs clean end to end, and a key file recording the expected output for every exercise.", E["ml_course"]),
        ("Computer vision course and practicals", "A 41 page course document, a 14 page practicals document, an executed notebook and a seven page reference sheet, plus three graded series from the IRSI programme.", E["cv_course"]),
        ("Network laboratory", "Ten GNS3 topologies with Cisco IOU layer two and layer three images, base configurations for each, VLAN, VTP and RIP designs, and a Packet Tracer activity set.", E["gns3_projects"]),
        ("MetaTrader system", "Twenty three expert advisors, seventeen indicators, eleven scripts, four hundred and sixty five include headers, a 35 kB manifest, a twelve role agent research pipeline and seven dated research lessons.", E["mq_manifest"]),
        ("EdgeGuard research programme", "A version three master specification, an IEEE Computer Society grant proposal, five LaTeX research documents including a loophole analysis, and three papers.", E["eg_spec"]),
    ],
    "declared": [
        ("The Architect path", "Low level systems, safety critical execution, embedded and kernel work. Target sectors: aerospace, automotive, semiconductors.", E["apps_md"]),
        ("The Trust path", "Distributed trust: ledgers, smart contracts, backend and payment systems. Target sectors: fintech, banking, payment processors.", E["apps_md"]),
        ("The Scale path", "Operating at scale: platforms, automation, data, applied machine learning. Target sectors: enterprise IT, consulting, cloud.", E["apps_md"]),
    ],
}

# --------------------------------------------------------------------------
# The methodology page.
# --------------------------------------------------------------------------

METHOD = {
    "intro": [
        "This map was produced by walking the filesystem. The scan script, the roots it visits, the depth limits and the entry caps are all in one file, and the machine totals on every page come from its output. Project figures and credential facts come from named artefacts on disk, each of which is opened and read before it is quoted. Nothing here is estimated, rounded up, or copied from a template.",
        "The scan ran on 23 November 2026 at 23:39:09 UTC. It visited fifty two roots across twelve domains and counted 209,873 files occupying 26,210,669,131 bytes. Of those files, 3,438 entries are indexed for browsing, because the rest live under directories that are skipped or would produce tens of thousands of duplicate rows.",
    ],
    "how": [
        ("Walk each root to a depth limit", "Each root in the scan table is walked to a fixed depth, between one and three levels. Below that depth the walk stops descending, but the file and directory counts for the root are still computed with a full recursive walk, so the totals are complete even where the listing is not."),
        ("Skip the noise directories", "Version control internals, dependency trees, virtual environments, build outputs and editor metadata are skipped by name. The lists are explicit and short, so it is possible to see exactly what was excluded."),
        ("Index a capped number of entries per root", "Each root contributes at most its cap of entries, between 20 and 220. The cap applies to browsing, not to counting. A root with 105,861 files contributes 120 browsable entries and still reports its true file count."),
        ("Record name, size, modification time and child count", "Every indexed entry carries its relative path, its size in bytes, its modification time as a Unix timestamp, whether it is a directory, and for directories the number of children beneath it. The modification time is what makes the deep time strata axis possible."),
        ("Record the recent file list", "The scanner also collects the modification time of every file it walks and keeps the twelve hundred most recent. This is what drives the recently touched list on the home page."),
        ("Sort and publish", "Entries are sorted directories first, then by path, and the whole structure is written to a single JavaScript file as a JSON assignment, so the site has no build step and no network dependency."),
    ],
    "limits": [
        ("The listing is capped, the counts are not", "A root can report 105,861 files and contribute 120 browsable rows. The two numbers answer different questions and the interface keeps them separate."),
        ("Depth limits hide structure", "At a depth of two, the listing shows the shape of a root but not its deep tree. The roots that matter are opened directly from the domain page if the full tree is needed."),
        ("Two roots are the same directory seen twice", "The GNS3 laboratory appears under networking and under cybersecurity, and the two SQL project roots differ only by capitalisation. Both are real entries in the scan table and both are shown."),
        ("Files and directories are counted differently", "The file count is a full recursive count. The directory count is the number of directories encountered, not the number of entries in the tree."),
        ("Modification times are local", "Every timestamp is the filesystem time on the machine at the moment of the scan. The strata axis buckets by calendar year, so timezone differences do not affect the shape."),
        ("This map is not the whole machine", "The scan visits fifty two selected roots. It is not a census of the filesystem, and the site says so rather than implying coverage it does not have."),
    ],
    "commands": [
        ("Regenerate the scan", "python3 scan.py data.js"),
        ("Rebuild the pages", "python3 build/generate.py"),
        ("Validate the content", "python3 build/generate.py --check"),
    ],
}

# --------------------------------------------------------------------------
# Page registry used by the navigation and the command palette.
# --------------------------------------------------------------------------

PAGE_REGISTRY = [
    {"href": "index.html", "label": "The Field", "group": "Pages", "note": "Atlas overview"},
    {"href": "domains.html", "label": "Domain Index", "group": "Pages", "note": "12 domains, every root folder"},
    {"href": "careers.html", "label": "Career Atlas", "group": "Pages", "note": "14 role dossiers"},
    {"href": "operator.html", "label": "The Operator", "group": "Pages", "note": "Identity and credentials"},
    {"href": "vision.html", "label": "Vision 2030", "group": "Pages", "note": "Research path and decision tree"},
    {"href": "methodology.html", "label": "Methodology", "group": "Pages", "note": "How this map was made"},
]
