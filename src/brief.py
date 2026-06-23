import json
import os


def load_buyer(lead_id):
    with open(f"output/extracted/{lead_id}.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_ranked(lead_id):
    with open(f"output/ranked/{lead_id}.json", "r", encoding="utf-8") as f:
        return json.load(f)


def create_brief(lead_id):
    buyer = load_buyer(lead_id)
    ranked = load_ranked(lead_id)
    flags = buyer.get("flags", [])

    lines = []

    lines.append("# Lead Brief\n")
    lines.append(f"**Lead ID:** {lead_id}\n")

    lines.append("## Buyer Criteria\n")
    lines.append(f"- **Budget Max:** {buyer.get('budget_max')}")
    lines.append(f"- **Locations:** {buyer.get('locations')}")
    lines.append(f"- **Beds Minimum:** {buyer.get('beds_min')}")
    lines.append(f"- **Buyer Type:** {buyer.get('buyer_type')}")
    lines.append("\n")

    lines.append("## Ranked Recommendations\n")

    if len(ranked["ranked_properties"]) == 0:

        if "out_of_scope" in flags:
            lines.append("## ⚠️ Agent Assessment\n")
            lines.append(
                "Buyer is requesting negotiation guidance on a specific property "
                "rather than seeking new recommendations.\n"
            )
            lines.append("### Suggested Realtor Action\n")
            lines.append("- Contact buyer directly")
            lines.append("- Discuss offer strategy")
            lines.append("- Review comparable sales")
            lines.append("- Explain that seller motivation information is unavailable")

        elif "insufficient_info" in flags:
            lines.append("## ⚠️ Agent Assessment\n")
            lines.append(
                "Buyer has expressed interest but has not provided enough criteria "
                "to generate reliable property recommendations.\n"
            )
            lines.append("### Suggested Realtor Action\n")
            lines.append("- Schedule a discovery call")
            lines.append("- Confirm budget range")
            lines.append("- Identify preferred neighborhoods")
            lines.append("- Determine investment strategy")

        else:
            lines.append("No property recommendations available.\n")

    else:
        for prop in ranked["ranked_properties"]:
            lines.append(f"### ✅ {prop['mls_number']}")
            lines.append(prop["match_reason"])
            lines.append("\n")

    lines.append("## Realtor Notes\n")
    for note in ranked["realtor_notes"]:
        lines.append(f"- {note}")

    os.makedirs("output/briefs", exist_ok=True)

    with open(f"output/briefs/{lead_id}.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"✅ Created brief for {lead_id}")


if __name__ == "__main__":
    files = os.listdir("output/extracted")

    for file in files:
        lead_id = file.replace(".json", "")
        create_brief(lead_id)