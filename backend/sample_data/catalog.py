"""Fictional employers, postings and candidates for local development."""

from dataclasses import dataclass

from app.models.job import JobStatus, JobType


@dataclass(frozen=True)
class Employer:
    owner: str
    name: str
    location: str
    industry: str
    description: str


EMPLOYERS = {
    "relaybase": Employer(
        "Nora Chen",
        "Relaybase",
        "San Francisco, CA",
        "Developer tools",
        "Relaybase helps engineering teams trace a release from the first commit to production. "
        "Our tools connect deployment events, service health and incident notes in one timeline.",
    ),
    "emberline": Employer(
        "Elias Bekele",
        "Emberline",
        "New York, NY",
        "Design",
        "Emberline is a design studio working with libraries, museums and independent publishers.",
    ),
    "fernway": Employer(
        "Priya Shah",
        "Fernway",
        "Portland, OR",
        "Energy",
        "Fernway helps housing cooperatives plan solar installations and track shared energy savings.",
    ),
    "tideframe": Employer(
        "Marcus Ellis",
        "Tideframe",
        "Seattle, WA",
        "Transportation",
        "Tideframe builds scheduling and passenger information tools for coastal transit operators.",
    ),
    "kite": Employer(
        "Amara Yusuf",
        "Kite & Co.",
        "Austin, TX",
        "Education",
        "We make collaborative lesson planning software for teachers and after-school programs.",
    ),
    "fieldnote": Employer(
        "Sofia Reyes",
        "Fieldnote",
        "Denver, CO",
        "Research",
        "Fieldnote helps field researchers record observations and publish searchable collections.",
    ),
}


@dataclass(frozen=True)
class Posting:
    employer: str
    title: str
    kind: JobType
    location: str
    salary: tuple[int, int]
    days_open: int
    days_left: int
    description: str
    requirements: str
    status: JobStatus = JobStatus.ACTIVE


POSTINGS = [
    Posting(
        "relaybase",
        "Frontend Engineer",
        JobType.FULL_TIME,
        "Remote",
        (88000, 116000),
        2,
        18,
        "Help engineers understand what changed during a release. You’ll build interactive timelines "
        "and dashboards that surface failing services while a deployment is in progress.\n\n"
        "Your first project will be a comparison view for two releases. You’ll pair with a designer, "
        "test prototypes with engineers on call and ship the feature behind a flag.",
        "• Experience building interfaces with React and TypeScript\n"
        "• Familiarity with keyboard navigation and accessible HTML\n"
        "• An example of a component you tested in a browser",
    ),
    Posting(
        "emberline",
        "Product Design Intern",
        JobType.INTERNSHIP,
        "New York, NY",
        (42000, 54000),
        3,
        22,
        "Prototype a mobile collection guide for museum visitors and run usability sessions with our design lead.",
        "Figma, interaction design and a case study showing how feedback shaped a prototype.",
    ),
    Posting(
        "fernway",
        "Data Analyst",
        JobType.FULL_TIME,
        "Portland, OR",
        (72000, 92000),
        4,
        15,
        "Turn meter readings into monthly savings reports and investigate gaps in sensor coverage.",
        "SQL, spreadsheets and experience explaining trends to a nontechnical audience.",
    ),
    Posting(
        "tideframe",
        "Backend Developer",
        JobType.FULL_TIME,
        "Seattle, WA",
        (85000, 112000),
        5,
        9,
        "Build Python services that match ferry locations to live timetables and notify riders of delays.",
        "Python, PostgreSQL, HTTP APIs and experience testing asynchronous tasks.",
    ),
    Posting(
        "kite",
        "UX Researcher",
        JobType.PART_TIME,
        "Remote",
        (38000, 47000),
        6,
        28,
        "Interview teachers about lesson planning and turn your findings into product recommendations.",
        "Interview planning, informed consent and qualitative analysis.",
    ),
    Posting(
        "fieldnote",
        "Mobile Engineer",
        JobType.CONTRACT,
        "Denver, CO",
        (94000, 118000),
        7,
        25,
        "Make offline field notes sync reliably when researchers return to cellular coverage.",
        "React Native, SQLite and experience handling interrupted network requests.",
    ),
    Posting(
        "relaybase",
        "Data Science Intern",
        JobType.INTERNSHIP,
        "Remote",
        (46000, 58000),
        8,
        6,
        "Use deployment logs to estimate how long a release will take. Compare your forecasts with "
        "a simple baseline and present the results to the engineering team.",
        "Python, pandas, SQL and experience evaluating a prediction model.",
    ),
    Posting(
        "tideframe",
        "Web Developer",
        JobType.FULL_TIME,
        "Remote",
        (75000, 99000),
        9,
        16,
        "Build a responsive departure board with accessible schedule changes and route alerts.",
        "JavaScript, CSS, web accessibility and experience consuming JSON APIs.",
    ),
    Posting(
        "kite",
        "Platform Intern",
        JobType.INTERNSHIP,
        "Austin, TX",
        (41000, 53000),
        10,
        11,
        "Help teachers import class rosters by improving CSV validation and error reporting.",
        "Python, unit testing and an interest in education.",
    ),
    Posting(
        "relaybase",
        "Software Engineer",
        JobType.FULL_TIME,
        "Remote",
        (95000, 125000),
        12,
        24,
        "Build the event pipeline behind our release timeline. Work across the Python API and React "
        "client to help on-call teams connect service alerts to the changes that caused them.",
        "Python, TypeScript, relational databases and experience debugging a production issue.",
    ),
    Posting(
        "emberline",
        "Creative Developer",
        JobType.CONTRACT,
        "Remote",
        (78000, 98000),
        14,
        14,
        "Build interactive reading experiences for a digital archive of illustrated books.",
        "Semantic HTML, CSS animation and familiarity with reduced motion preferences.",
    ),
    Posting(
        "fernway",
        "Energy Systems Intern",
        JobType.INTERNSHIP,
        "Portland, OR",
        (44000, 52000),
        15,
        19,
        "Model rooftop solar production and compare the estimates to actual output.",
        "Coursework in electrical engineering or applied mathematics and basic Python.",
    ),
    Posting(
        "fieldnote",
        "Research Assistant",
        JobType.PART_TIME,
        "Denver, CO",
        (32000, 41000),
        17,
        21,
        "Check location metadata and prepare field observations for publication.",
        "Spreadsheet skills, careful documentation and familiarity with GIS.",
    ),
    Posting(
        "relaybase",
        "Technical Writer",
        JobType.PART_TIME,
        "Remote",
        (48000, 64000),
        18,
        12,
        "Write a quickstart that takes a new developer from an empty project to a working release feed.",
        "Technical editing, Git and experience writing tutorials with runnable examples.",
    ),
    Posting(
        "fernway",
        "Python Developer",
        JobType.CONTRACT,
        "Remote",
        (82000, 103000),
        19,
        8,
        "Build a billing reconciliation tool that flags unusual readings before invoices go out.",
        "Python, SQL and familiarity with automated integration tests.",
    ),
    Posting(
        "relaybase",
        "QA Engineer",
        JobType.FULL_TIME,
        "San Francisco, CA",
        (79000, 98000),
        22,
        30,
        "Build browser tests for deployment approvals and investigate intermittent failures in CI.",
        "Playwright, TypeScript and experience reproducing bugs.",
    ),
    Posting(
        "relaybase",
        "DevOps Intern",
        JobType.INTERNSHIP,
        "Remote",
        (50000, 61000),
        28,
        -2,
        "Measure build times and help teams diagnose slow CI jobs.",
        "Linux, shell scripting and Git.",
    ),
    Posting(
        "relaybase",
        "API Developer",
        JobType.FULL_TIME,
        "Remote",
        (89000, 115000),
        33,
        -5,
        "Maintain our public API and build webhook delivery tools.",
        "HTTP, SQL and automated testing.",
        JobStatus.CLOSED,
    ),
    Posting(
        "relaybase",
        "Product Analyst",
        JobType.FULL_TIME,
        "Remote",
        (76000, 96000),
        16,
        35,
        "Study how teams configure their first deployment.",
        "SQL and product analytics.",
        JobStatus.DRAFT,
    ),
]

# Each introduction belongs to a different applicant in the engineering pipeline.
APPLICANTS = {
    "Maya Patel": "I built a live incident feed and added keyboard shortcuts for on-call engineers.",
    "Noah Kim": "I maintain a Python client that retries failed deliveries without duplicating events.",
    "Liya Tesfaye": "I built an accessible timeline for tracking changes to public transit routes.",
    "Mateo Cruz": "My team replaced a daily batch report with a live service health dashboard.",
    "Zara Ahmed": "I wrote a test harness that replays webhooks against a local copy of our API.",
    "Ethan Cole": "I traced a slow release report to a missing index and documented the query plan.",
    "Hana Park": "I paired with support engineers to redesign how we display failed imports.",
    "Leo Martin": "I maintain an internal library of React components for monitoring dashboards.",
    "Amina Diallo": "I improved the alert history view for a network operations team.",
    "Theo Davis": "I added request tracing to a Python service that processes delivery events.",
    "Selam Abebe": "I built a log viewer that groups related errors across multiple services.",
    "Jonas Berg": "I designed a PostgreSQL schema for keeping a complete audit log of releases.",
    "Rina Ito": "I used Playwright to test permissions across a team management portal.",
    "Elena Silva": "I added a release comparison view to our internal deployment tools.",
    "Owen Reed": "I built a status page that stays responsive during bursts of incident reports.",
    "Nia Brooks": "I helped our operations team replace manual checks with an automated release checklist.",
}
