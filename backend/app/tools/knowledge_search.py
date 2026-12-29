KNOWLEDGE_BASE = [
    {
        "topic": "industry",
        "text": "Sri Lanka's gem sector includes mining, cutting, "
                "polishing, dealing and jewellery manufacturing.",
        "source": "Demo industry note",
    },
    {
        "topic": "licensing",
        "text": "Research the National Gem and Jewellery Authority "
                "for dealer licensing requirements.",
        "source": "Demo licensing note",
    },
    {
        "topic": "export",
        "text": "Research NGJA and Sri Lanka Customs for the "
                "documented gem export procedure.",
        "source": "Demo export note",
    },
    {
        "topic": "compliance",
        "text": "Consult the applicable NGJA guidance for customer "
                "due diligence and record keeping obligations.",
        "source": "Demo compliance note",
    },
]


def search_knowledge_base(query: str) -> list[dict[str, str]]:
    query = query.lower().strip()

    if not query:
        return []

    # Match the planned topic before the original question.
    task_focus = query.split(" relevant to:", 1)[0]

    return [
        item
        for item in KNOWLEDGE_BASE
        if item["topic"] in task_focus
        or (item["topic"] == "licensing" and "licence" in task_focus)
    ]