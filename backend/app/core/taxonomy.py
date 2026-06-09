from app.core.constants import DEFAULT_INTENT_TAG, DEFAULT_TECHNICAL_TAG
from app.schemas import IntentTagDefinition, TagDefinition

TECHNICAL_TAG_DEFINITIONS: list[TagDefinition] = [
    TagDefinition(
        key="technical_deep_dive",
        label="Technical Deep Dive",
        description=(
            "Detailed engineering explanation, architecture, systems, "
            "databases, protocols, compilers, or performance analysis."
        ),
    ),
    TagDefinition(
        key="new_tool_or_library",
        label="New Tool or Library",
        description=(
            "Libraries, frameworks, APIs, developer tooling, models, or "
            "open source releases people may want to try."
        ),
    ),
    TagDefinition(
        key="company_or_startup_news",
        label="Company or Startup News",
        description=(
            "Fundraising, acquisitions, shutdowns, launches, strategy, "
            "layoffs, pricing, or product/business news."
        ),
    ),
    TagDefinition(
        key="ai_ml",
        label="AI / ML",
        description=(
            "LLMs, machine learning, agents, model behavior, inference, "
            "evaluations, or AI products."
        ),
    ),
    TagDefinition(
        key="security_privacy",
        label="Security / Privacy",
        description=(
            "Security incidents, vulnerabilities, privacy concerns, "
            "compliance, cryptography, or authentication."
        ),
    ),
    TagDefinition(
        key="science_research",
        label="Science / Research",
        description=(
            "Academic or scientific research, papers, biology, physics, "
            "medicine, climate, space, or psychology."
        ),
    ),
    TagDefinition(
        key="policy_regulation_law",
        label="Policy / Regulation / Law",
        description=(
            "Government, courts, regulation, antitrust, labor, copyright, "
            "AI policy, or internet governance."
        ),
    ),
    TagDefinition(
        key="career_work_culture",
        label="Career / Work / Culture",
        description=(
            "Hiring, interviewing, remote work, management, productivity, "
            "burnout, or compensation."
        ),
    ),
    TagDefinition(
        key="opinion_analysis",
        label="Opinion / Analysis",
        description=(
            "Essays, arguments, hot takes, reflections, criticism, or "
            "non-news analysis."
        ),
    ),
    TagDefinition(
        key="show_hn_launch",
        label="Show HN / Launch",
        description=(
            "Show HN, Ask HN, Launch HN, or personal project announcements."
        ),
    ),
    TagDefinition(
        key="historical_or_retrospective",
        label="Historical / Retrospective",
        description=(
            "History of technology, old systems, founder stories, "
            "postmortems, or how things used to work."
        ),
    ),
    TagDefinition(
        key="announcement",
        label="Announcement",
        description="A release, launch, funding event, acquisition, or policy change.",
    ),
    TagDefinition(
        key="tutorial",
        label="Tutorial",
        description="Teaches how to do something.",
    ),
    TagDefinition(
        key="reference",
        label="Reference",
        description="Documentation, cheat sheet, or explainer material.",
    ),
    TagDefinition(
        key="benchmark",
        label="Benchmark",
        description="Performance comparison, evaluation, or ranking.",
    ),
    TagDefinition(
        key="postmortem",
        label="Postmortem",
        description="Incident review, failure analysis, or lessons learned.",
    ),
    TagDefinition(
        key="paper",
        label="Paper",
        description="Academic or research paper.",
    ),
    TagDefinition(
        key="discussion_prompt",
        label="Discussion Prompt",
        description="Ask HN, question, or debate starter.",
    ),
    TagDefinition(
        key="personal_story",
        label="Personal Story",
        description="Career story, founder story, or personal essay.",
    ),
    TagDefinition(
        key="investigation",
        label="Investigation",
        description="Original reporting, data analysis, or expose.",
    ),
    TagDefinition(
        key="demo_project",
        label="Demo Project",
        description="Interactive demo, repository, or side project.",
    ),
    TagDefinition(
        key="other",
        label="Other",
        description="Does not fit cleanly into another technical tag.",
    ),
]

INTENT_TAG_DEFINITIONS: list[IntentTagDefinition] = [
    IntentTagDefinition(
        key="read_now",
        label="Read Now",
        description="High-signal content worth opening immediately.",
    ),
    IntentTagDefinition(
        key="skim",
        label="Skim",
        description="Useful but not urgent.",
    ),
    IntentTagDefinition(
        key="save_for_later",
        label="Save for Later",
        description="Long-form or deep content that may require dedicated time.",
    ),
    IntentTagDefinition(
        key="discuss_with_team",
        label="Discuss With Team",
        description="Relevant for engineering or product discussion.",
    ),
    IntentTagDefinition(
        key="try_this",
        label="Try This",
        description="A tool, library, or product worth testing.",
    ),
    IntentTagDefinition(
        key="watch_risk",
        label="Watch Risk",
        description="Security, legal, or business risk worth monitoring.",
    ),
    IntentTagDefinition(
        key="ignore",
        label="Ignore",
        description="Low signal, duplicate, shallow, or irrelevant.",
    ),
]

TECHNICAL_TAG_KEYS = {definition.key for definition in TECHNICAL_TAG_DEFINITIONS}
INTENT_TAG_KEYS = {definition.key for definition in INTENT_TAG_DEFINITIONS}


def validate_technical_tags(tag_keys: list[str]) -> list[str]:
    valid_tag_keys = [tag_key for tag_key in tag_keys if tag_key in TECHNICAL_TAG_KEYS]
    return valid_tag_keys or [DEFAULT_TECHNICAL_TAG]


def validate_intent_tags(tag_keys: list[str]) -> list[str]:
    valid_tag_keys = [tag_key for tag_key in tag_keys if tag_key in INTENT_TAG_KEYS]
    return valid_tag_keys or [DEFAULT_INTENT_TAG]


def get_technical_tag_definition(tag_key: str) -> TagDefinition | None:
    for definition in TECHNICAL_TAG_DEFINITIONS:
        if definition.key == tag_key:
            return definition
    return None


def get_intent_tag_definition(tag_key: str) -> IntentTagDefinition | None:
    for definition in INTENT_TAG_DEFINITIONS:
        if definition.key == tag_key:
            return definition
    return None
