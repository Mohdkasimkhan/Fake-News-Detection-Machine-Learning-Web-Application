
import json
from gemini_service import client, MODEL_NAME


def analyze_evidence(news, search_results):

    if not news or not news.strip():
        return {
            "success": False,
            "error": "News claim is required."
        }

    if not search_results:
        return {
            "success": True,
            "verdict": "INSUFFICIENT EVIDENCE",
            "summary": "No relevant search evidence was found.",
            "supporting_evidence": [],
            "contradicting_evidence": [],
            "limitations": [
                "No relevant sources were available for comparison."
            ]
        }

    evidence_text = json.dumps(
        search_results,
        ensure_ascii=False,
        indent=2
    )

    prompt = f"""
You are an evidence analysis assistant for TruthLens AI.

Your task is to compare a news claim with the supplied web search results.

NEWS CLAIM:
{news}

RETRIEVED WEB EVIDENCE:
{evidence_text}

Analyze the evidence carefully.

Choose exactly one verdict:
- SUPPORTED
- CONTRADICTED
- MIXED EVIDENCE
- INSUFFICIENT EVIDENCE

Rules:
1. Use only the supplied search results.
2. Never invent sources, facts, quotations or URLs.
3. Do not treat search-result relevance as proof.
4. Distinguish direct evidence from indirect or unrelated evidence.
5. If evidence is insufficient, choose INSUFFICIENT EVIDENCE.
6. If sources disagree, choose MIXED EVIDENCE.
7. Do not assume that absence of evidence proves a claim false.
8. Be neutral and explain limitations.
9. A search snippet alone may be incomplete or misleading.

Return ONLY valid JSON in this exact structure:

{{
    "verdict": "SUPPORTED",
    "summary": "Short explanation of the verdict.",
    "supporting_evidence": [
        {{
            "title": "Source title",
            "url": "Exact supplied source URL",
            "reason": "How this source supports the claim."
        }}
    ],
    "contradicting_evidence": [
        {{
            "title": "Source title",
            "url": "Exact supplied source URL",
            "reason": "How this source contradicts the claim."
        }}
    ],
    "limitations": [
        "Important limitations of the available evidence."
    ]
}}
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        response_text = response.text.strip()

        # Remove Markdown code fences if returned
        if response_text.startswith("```"):
            response_text = response_text.split("\n", 1)[1]
            response_text = response_text.rsplit("```", 1)[0]

        result = json.loads(response_text)

        allowed_verdicts = {
            "SUPPORTED",
            "CONTRADICTED",
            "MIXED EVIDENCE",
            "INSUFFICIENT EVIDENCE"
        }

        if result.get("verdict") not in allowed_verdicts:
            raise ValueError("Invalid evidence verdict.")

        # Validate that cited URLs came from retrieved results
        allowed_urls = {
            item.get("url")
            for item in search_results
            if item.get("url")
        }

        for category in [
            "supporting_evidence",
            "contradicting_evidence"
        ]:
            for item in result.get(category, []):
                if item.get("url") not in allowed_urls:
                    item["url"] = ""
                    item["reason"] = (
                        "Citation could not be matched to a supplied URL."
                    )

        return {
            "success": True,
            **result
        }

    except Exception as error:
        print("Evidence Analysis Error:", error)

        return {
            "success": False,
            "error": "Unable to analyze the available evidence."
        }
