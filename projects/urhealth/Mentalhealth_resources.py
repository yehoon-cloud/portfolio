

RESOURCES = {
    "Stress": [
        {"title": "NIMH: I'm So Stressed Out! Fact Sheet", "type": "article",
         "url": "https://www.nimh.nih.gov/health/publications/so-stressed-out-fact-sheet",
         "description": "Explains stress and ways to cope."},
        {"title": "APA: Stress", "type": "article",
         "url": "https://www.apa.org/topics/stress",
         "description": "Research-based tips for managing everyday stress."},
    ],
    "Anxiety": [
        {"title": "ADAA: Anxiety Disorders", "type": "article",
         "url": "https://adaa.org",
         "description": "Information on anxiety and treatment options."},
        {"title": "NIMH: Anxiety Disorders", "type": "article",
         "url": "https://www.nimh.nih.gov/health/topics/anxiety-disorders",
         "description": "Signs, symptoms, and treatments for anxiety."},
    ],
    "Sleep": [
        {"title": "Sleep Foundation", "type": "article",
         "url": "https://www.sleepfoundation.org",
         "description": "Sleep hygiene tips and sleep science."},
        {"title": "CDC: Sleep", "type": "article",
         "url": "https://www.cdc.gov/sleep/",
         "description": "How much sleep you need and tips for better sleep."},
    ],
    "Self-Care": [
        {"title": "Mental Health America: Tools & Screening", "type": "tool",
         "url": "https://mhanational.org",
         "description": "Wellness tools and free screenings."},
        {"title": "NIMH: Caring for Your Mental Health", "type": "article",
         "url": "https://www.nimh.nih.gov/health/topics/caring-for-your-mental-health",
         "description": "Simple self-care habits that support mental health."},
    ],
    "Social Well-Being": [
        {"title": "NAMI Peer-to-Peer & Connection Groups", "type": "community",
         "url": "https://www.nami.org",
         "description": "Free peer-led support groups."},
        {"title": "NIH: Social Wellness Toolkit", "type": "article",
         "url": "https://www.nih.gov/health-information/social-wellness-toolkit",
         "description": "Ways to build and keep healthy relationships."},
    ],
}

CRISIS_RESOURCES = [
    {"title": "988 Suicide & Crisis Lifeline",
     "contact": "Call or text 988, or chat at 988lifeline.org"},
    {"title": "Crisis Text Line",
     "contact": "Text HOME to 741741"},
    {"title": "Veterans Crisis Line",
     "contact": "Dial 988 then press 1, or text 838255"},
    {"title": "Trevor Project (LGBTQ+ youth)",
     "contact": "Call 1-866-488-7386, or text START to 678-678"},
    {"title": "SAMHSA National Helpline",
     "contact": "1-800-662-4357 (free, confidential, 24/7)"},
    {"title": "Emergency",
     "contact": "Call 911"},
]

CATEGORY_TOPICS = {
    "Physical Well-Being": ["Sleep"],
    "Emotional Well-Being": ["Stress", "Anxiety"],
    "Healthy Habits": ["Sleep"],
    "Social Support & Safety": ["Social Well-Being"],
    "Life Balance & Self-Care": ["Self-Care"]
}

def recommend_resources(category_scores, threshold=3):

    recommendations = {}

    for category, score in category_scores.items():
        if score <= threshold and category in CATEGORY_TOPICS:
            recommendations[category] = {
                topic: RESOURCES[topic] for topic in CATEGORY_TOPICS[category]
            }

    return recommendations

def get_resources(topic, resource_type=None):

    items = RESOURCES.get(topic, [])
    if resource_type:
        items = [r for r in items if r["type"] == resource_type]
    return items

def show_crisis_resources():

    print("\nNeed help right now?")
    for c in CRISIS_RESOURCES:
        print(f"  {c['title']}: {c['contact']}")

def show_resources(topic):

    if topic in RESOURCES:
        print("\n---", topic, "Resources ---")

        for r in RESOURCES[topic]:
            print(f"- [{r['type']}] {r['title']}")
            print(f"    {r['description']}")
            print(f"    {r['url']}")

        show_crisis_resources()
    else:
        print("No resources found for this topic.")

def display_topics():

    print("\n--- Mental Health Resources ---")
    for i, topic in enumerate(RESOURCES, start=1):
        print(f"{i}. {topic}")

def select_resource():

    topics = list(RESOURCES.keys())

    display_topics()

    choice = input(f"\nChoose a topic (1-{len(topics)}): ")

    if choice.isdigit():
        choice = int(choice)

        if 1 <= choice <= len(topics):
            show_resources(topics[choice - 1])
            return topics[choice - 1]

    print("Invalid choice.")
    return None

if __name__ == "__main__":
    select_resource()