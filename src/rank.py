import json
import os

from groq import Groq
from dotenv import load_dotenv


load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def load_buyer(lead_id):

    with open(
        f"output/extracted/{lead_id}.json",
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


def load_shortlist(lead_id):

    with open(
        f"output/shortlist/{lead_id}.json",
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


def rank_properties(lead_id):

    buyer = load_buyer(
        lead_id
    )

    shortlist = load_shortlist(
        lead_id
    )

    # Handle edge cases without LLM

    if len(shortlist) == 0:

        notes = []

        if "out_of_scope" in buyer.get(
            "flags",
            []
        ):

            notes.append(
                "Buyer is requesting negotiation guidance rather than property recommendations."
            )

        elif "insufficient_info" in buyer.get(
            "flags",
            []
        ):

            notes.append(
                "Buyer did not provide enough information to generate recommendations."
            )

        else:

            notes.append(
                "No suitable properties matched the buyer criteria."
            )

        return {
            "ranked_properties": [],
            "realtor_notes": notes
        }

    prompt = f"""
You are a real estate ranking assistant.

Buyer Criteria:

{json.dumps(buyer, indent=2)}

Candidate Properties:

{json.dumps(shortlist, indent=2)}

Choose the best 3 to 5 properties.

Consider:
- budget fit
- property type fit
- location fit
- features fit
- buyer goals

Return ONLY valid JSON.

Format:

{{
  "ranked_properties": [
    {{
      "mls_number": "...",
      "match_reason": "..."
    }}
  ],
  "realtor_notes": [
    "..."
  ]
}}
"""

    try:

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        content = (
            response
            .choices[0]
            .message.content
        )
         

        content = content.replace(
    "```json",
    ""
)

        content = content.replace(
    "```",
    ""
)

        content = content.strip()

        return json.loads(
    content
)  

    except Exception as e:

        print("\n========== RANK ERROR ==========")
        print(type(e))
        print(repr(e))
        print("================================\n")

        return {
            "ranked_properties": [],
            "realtor_notes": [
                "Ranking stage failed."
            ]
        }


if __name__ == "__main__":

    os.makedirs(
        "output/ranked",
        exist_ok=True
    )

    extracted_files = os.listdir(
    "output/extracted"
)

for file in extracted_files:

        lead_id = file.replace(
            ".json",
            ""
        )

        print(
            f"Ranking {lead_id}..."
        )

        result = rank_properties(
            lead_id
        )

        with open(
            f"output/ranked/{lead_id}.json",
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                result,
                f,
                indent=4
            )

        print(
            f"Saved ranked output for {lead_id}"
        )