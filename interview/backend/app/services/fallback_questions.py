"""
Role-based curated interview questions fallback bank.
Used when AI is in mock mode or when network/LLM provider calls fail.
"""
from typing import List, Dict, Any, Optional

FALLBACK_QUESTIONS: Dict[str, Dict[str, List[Dict[str, str]]]] = {
    "software engineer": {
        "hr": [
            {"question": "Tell me about yourself and what drew you to software engineering.", "hint": "Walk through your journey and highlight core achievements concisely.", "difficulty": "easy"},
            {"question": "How do you prefer to collaborate with cross-functional teams like Product and Design?", "hint": "Focus on active listening, empathy, and early technical alignment.", "difficulty": "medium"},
            {"question": "Where do you see your technical career progressing over the next three years?", "hint": "Mention specific engineering domains or architectural leadership goals.", "difficulty": "medium"},
            {"question": "What kind of engineering culture helps you do your best work?", "hint": "Discuss autonomy, blameless postmortems, and engineering velocity.", "difficulty": "easy"},
            {"question": "How do you maintain work-life balance during high-pressure sprint deadlines?", "hint": "Share prioritization methods and proactive communication.", "difficulty": "medium"},
        ],
        "technical": [
            {"question": "Explain how you design a system to handle high concurrency and prevent race conditions.", "hint": "Discuss locking strategies, database isolation levels, or event-driven patterns.", "difficulty": "hard"},
            {"question": "What criteria do you use when deciding between SQL and NoSQL for a new microservice?", "hint": "Contrast schema rigidity, read/write patterns, and transaction guarantees.", "difficulty": "medium"},
            {"question": "How do you approach debugging a subtle production memory leak or CPU spike?", "hint": "Outline your profiling tools, metric logging, and systematic rollback process.", "difficulty": "hard"},
            {"question": "Walk me through how you optimize database queries with millions of records.", "hint": "Mention query execution plans, indexing strategies, and caching layers.", "difficulty": "medium"},
            {"question": "What is your approach to automated testing across unit, integration, and end-to-end levels?", "hint": "Discuss the testing pyramid and balancing coverage with CI build speed.", "difficulty": "easy"},
        ],
        "behavioural": [
            {"question": "Describe a time when you strongly disagreed with a technical decision made by your lead. How did you handle it?", "hint": "Use the STAR method: explain how you presented data without being confrontational.", "difficulty": "hard"},
            {"question": "Tell me about a complex project where unexpected scope changes threatened the delivery date.", "hint": "Highlight ruthless prioritization and clear stakeholder updates.", "difficulty": "medium"},
            {"question": "Give an example of a mistake you made that impacted production. What did you learn?", "hint": "Emphasize ownership, resolution speed, and post-mortem safeguards.", "difficulty": "medium"},
            {"question": "Describe a scenario where you mentored a junior engineer or helped unblock a teammate.", "hint": "Focus on patience, pairing techniques, and empowering their independence.", "difficulty": "easy"},
            {"question": "Tell me about a time you identified technical debt and successfully advocated to resolve it.", "hint": "Quantify how addressing the debt improved delivery velocity or reliability.", "difficulty": "medium"},
        ],
        "communication": [
            {"question": "How do you explain a complex architectural bottleneck to a non-technical product manager?", "hint": "Use intuitive analogies and focus on business impact rather than jargon.", "difficulty": "medium"},
            {"question": "Describe how you write pull request descriptions and conduct code reviews with constructive feedback.", "hint": "Talk about context-sharing, positive reinforcement, and actionable suggestions.", "difficulty": "easy"},
            {"question": "Tell me about a time when miscommunication delayed a feature launch. How did you recover?", "hint": "Explain how you clarified ownership and aligned written specifications.", "difficulty": "medium"},
            {"question": "How do you handle delivering critical feedback to a peer on their code or design?", "hint": "Focus on the code rather than the person, citing clear technical principles.", "difficulty": "medium"},
            {"question": "How do you structure an incident post-mortem to foster a blameless culture?", "hint": "Focus on systemic vulnerabilities rather than individual fault.", "difficulty": "easy"},
        ],
        "situational": [
            {"question": "Imagine your team is 48 hours away from a major launch and a critical P0 bug is found. What do you do?", "hint": "Discuss triage, stakeholder alignment, hotfix feasibility, and rollback planning.", "difficulty": "hard"},
            {"question": "You inherit a legacy monolith with no tests and need to add a feature urgently. What is your strategy?", "hint": "Explain characterization testing and the strangler fig or modular refactoring pattern.", "difficulty": "hard"},
            {"question": "Two senior team members have conflicting architectural proposals and the team is stalled. How do you resolve it?", "hint": "Suggest building lightweight spikes or defining measurable proof-of-concept criteria.", "difficulty": "medium"},
            {"question": "A third-party API your service relies on goes down intermittently. How do you build resilience?", "hint": "Discuss circuit breakers, retries with exponential backoff, and graceful fallback states.", "difficulty": "medium"},
            {"question": "You are asked to implement a shortcut that violates security best practices to meet a demo deadline. How do you respond?", "hint": "Stand firm on security while proposing an alternative phased rollout.", "difficulty": "hard"},
        ],
        "motivational": [
            {"question": "What technical challenge in software development currently excites you the most?", "hint": "Speak passionately about a specific modern tool, language, or system paradigm.", "difficulty": "easy"},
            {"question": "How do you continuously learn and keep up with rapidly changing technologies?", "hint": "Mention personal projects, reading RFCs/blogs, and experimenting with new paradigms.", "difficulty": "easy"},
            {"question": "What was the most rewarding feature or product you ever shipped, and why?", "hint": "Connect technical execution to tangible end-user value and satisfaction.", "difficulty": "medium"},
            {"question": "What drives you to write clean, maintainable code even when under tight deadlines?", "hint": "Discuss code stewardship and respecting the teammates who will maintain it.", "difficulty": "easy"},
            {"question": "What inspires you about our engineering organization and the problems we solve?", "hint": "Show alignment with the mission, scale, and customer impact.", "difficulty": "medium"},
        ],
    }
}

DEFAULT_QUESTIONS: Dict[str, List[Dict[str, str]]] = {
    "hr": [
        {"question": "Walk me through your background and how your past experience prepares you for this role.", "hint": "Give a crisp summary emphasizing your key career turning points.", "difficulty": "easy"},
        {"question": "What work environment and management style allows you to perform at your best?", "hint": "Be authentic about how you like feedback and autonomy.", "difficulty": "easy"},
        {"question": "What are your core career goals over the next two to three years?", "hint": "Align your personal growth with expanding responsibilities in this domain.", "difficulty": "medium"},
        {"question": "Why are you interested in making a transition to our company at this stage of your career?", "hint": "Reference specific aspects of the company's product, culture, or scale.", "difficulty": "medium"},
        {"question": "How do you manage stress and maintain high output during demanding quarters?", "hint": "Mention time-blocking, boundary setting, and proactive team communication.", "difficulty": "medium"},
    ],
    "technical": [
        {"question": "What core methodology or framework do you rely on to solve ambiguous problems in your domain?", "hint": "Break down your mental model from problem definition to validation.", "difficulty": "medium"},
        {"question": "Can you describe a technically challenging project you led from inception to completion?", "hint": "Highlight the key obstacles, technical trade-offs, and final metrics.", "difficulty": "hard"},
        {"question": "How do you evaluate new tools, frameworks, or processes before introducing them to your team?", "hint": "Discuss pilot testing, team onboarding costs, and measurable ROI.", "difficulty": "medium"},
        {"question": "What is your approach to identifying and mitigating operational bottlenecks?", "hint": "Detail data-driven observation, root-cause analysis, and incremental fixes.", "difficulty": "hard"},
        {"question": "How do you maintain quality standards when delivery pressure is elevated?", "hint": "Talk about non-negotiable checks vs negotiable secondary features.", "difficulty": "medium"},
    ],
    "behavioural": [
        {"question": "Tell me about a time you had to deliver bad news or an unexpected delay to key stakeholders.", "hint": "Use the STAR format: highlight honesty, mitigation plans, and subsequent trust built.", "difficulty": "hard"},
        {"question": "Describe a situation where a project failed or fell short of expectations. What was your takeaway?", "hint": "Take accountable ownership and articulate the concrete improvements made since.", "difficulty": "medium"},
        {"question": "Can you share an experience where you had to persuade teammates to adopt an unpopular but necessary change?", "hint": "Focus on data, active listening to objections, and collaborative iteration.", "difficulty": "medium"},
        {"question": "Give an example of how you resolved a team conflict to keep a project moving forward.", "hint": "Show empathy, objective criteria, and commitment to shared goals.", "difficulty": "medium"},
        {"question": "Tell me about a time you took on a responsibility that was outside your formal job description.", "hint": "Demonstrate initiative and customer/team-first mindset.", "difficulty": "easy"},
    ],
    "communication": [
        {"question": "How do you tailor your communication when presenting to executives versus your immediate team?", "hint": "Contrast high-level strategic summaries with operational and technical details.", "difficulty": "medium"},
        {"question": "Describe a time when you received difficult feedback. How did you react and what changes did you make?", "hint": "Demonstrate growth mindset, openness, and concrete behavioral follow-up.", "difficulty": "medium"},
        {"question": "How do you ensure cross-functional alignment when requirements are constantly shifting?", "hint": "Discuss living documentation, recurring standups, and clear change logs.", "difficulty": "easy"},
        {"question": "Can you give an example of an occasion where clear written communication resolved confusion on a project?", "hint": "Explain how structured FAQs or specifications eliminated ambiguity.", "difficulty": "easy"},
        {"question": "How do you encourage quiet or junior team members to contribute their ideas during discussions?", "hint": "Focus on psychological safety, inclusive facilitation, and async input.", "difficulty": "easy"},
    ],
    "situational": [
        {"question": "If you are handed three urgent, high-priority projects with overlapping deadlines, how do you prioritize?", "hint": "Explain impact vs effort matrix, stakeholder communication, and setting expectations.", "difficulty": "medium"},
        {"question": "Suppose your team is asked to ship a feature by the end of the week, but key data is missing. What do you do?", "hint": "Discuss sensible default assumptions, risk assessment, and fast prototyping.", "difficulty": "hard"},
        {"question": "How would you handle a situation where a key collaborator is consistently missing milestones?", "hint": "Approach with empathy first to uncover root causes, then establish clear checkpoints.", "difficulty": "medium"},
        {"question": "If customer feedback contradicts the direction your leadership wants to take, how do you navigate it?", "hint": "Bridge the gap with qualitative feedback, telemetry data, and compromise options.", "difficulty": "hard"},
        {"question": "You realize half-way through a project that the initial approach is flawed. What is your next move?", "hint": "Explain stopping early, transparently flagging risks, and proposing the pivot.", "difficulty": "hard"},
    ],
    "motivational": [
        {"question": "What is the single most important factor that keeps you engaged and motivated in your work?", "hint": "Connect personal intrinsic drivers to the impact of your contributions.", "difficulty": "easy"},
        {"question": "How do you stay resilient and maintain morale when a prolonged initiative faces headwinds?", "hint": "Focus on celebrating incremental wins and reinforcing the larger mission.", "difficulty": "medium"},
        {"question": "What is an accomplishment in your career that you are most proud of, and what made it special?", "hint": "Highlight the challenges overcome and the lasting value left behind.", "difficulty": "easy"},
        {"question": "What new skill or knowledge area are you currently investing personal time to develop?", "hint": "Demonstrate curiosity, self-discipline, and forward-looking growth.", "difficulty": "easy"},
        {"question": "Why do you feel this specific role matches your long-term career ambition?", "hint": "Bridge where you have been with where this position enables you to go.", "difficulty": "medium"},
    ],
}


def get_fallback_questions_for_role(
    job_role: Optional[str],
    category: Optional[str] = None,
    count: int = 5,
) -> List[Dict[str, Any]]:
    """
    Return curated questions matching the role and category.
    If category is None or 'all', returns a balanced mix across categories.
    """
    normalized_role = (job_role or "").lower()
    role_key = None
    for key in FALLBACK_QUESTIONS.keys():
        if key in normalized_role:
            role_key = key
            break

    catalog = FALLBACK_QUESTIONS[role_key] if role_key else DEFAULT_QUESTIONS

    if category and category.lower() in catalog:
        pool = catalog[category.lower()]
        results = []
        for item in pool[:count]:
            copy_item = item.copy()
            copy_item["question_type"] = category.lower()
            results.append(copy_item)
        return results

    # Mixed category selection
    categories = ["hr", "technical", "behavioural", "communication", "situational", "motivational"]
    results = []
    cat_idx = 0
    while len(results) < count:
        curr_cat = categories[cat_idx % len(categories)]
        pool = catalog.get(curr_cat, DEFAULT_QUESTIONS[curr_cat])
        item_idx = len(results) // len(categories)
        if item_idx < len(pool):
            item = pool[item_idx].copy()
            item["question_type"] = curr_cat
            results.append(item)
        else:
            item = pool[0].copy()
            item["question_type"] = curr_cat
            results.append(item)
        cat_idx += 1

    return results[:count]
