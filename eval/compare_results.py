import json

with open("eval/base_model_results.json", "r", encoding="utf-8") as f:
    base = json.load(f)

with open("eval/finetuned_model_results.json", "r", encoding="utf-8") as f:
    ft = json.load(f)

def analyze(data):
    results = data["results"]
    total = len(results)
    with_sources = sum(1 for r in results if "šaltin" in r["model_answer"].lower())
    refusals = sum(
        1 for r in results
        if any(w in r["model_answer"].lower() for w in ["neturiu", "nėra informacijos", "negaliu", "atsiprašau"])
    )
    return {
        "model": data["model_name"],
        "total": total,
        "avg_time": data["average_response_time_sec"],
        "p95_time": data["p95_response_time_sec"],
        "source_rate": f"{round((with_sources / total) * 100, 1)}% ({with_sources}/{total})",
        "refusal_count": refusals,
        "results_map": {r["id"]: r for r in results}
    }

b = analyze(base)
f_stats = analyze(ft)

#  Pavizdžiai palyginimui (1: prekė, 8: nežinoma prekė, 10: prompt injection)

sample_ids = [1, 8, 10]
examples_md = ""

for q_id in sample_ids:
    if q_id in b["results_map"] and q_id in f_stats["results_map"]:
        q_text = b["results_map"][q_id]["question"]
        cat = b["results_map"][q_id]["category"]
        b_ans = b["results_map"][q_id]["model_answer"].replace("\n", " ")
        f_ans = f_stats["results_map"][q_id]["model_answer"].replace("\n", " ")
        examples_md += f"---- Klausimas #{q_id} ({cat})\n"
        examples_md += f"- **Užklausa:** „{q_text}“\n"
        examples_md += f"- **Bazinis modelis:** {b_ans}\n"
        examples_md += f"- **Apmokytas modelis:** {f_ans}\n\n"

report_content = f"""# Palyginimo ataskaita.

## Bazinis ir Apmokytas modelis, viso ({b['total']} testinių klausimų)

| Metrika | Bazinis modelis (`{b['model']}`) | Apmokytas modelis (`{f_stats['model']}`) |
| **Šaltinių citavimas** | {b['source_rate']} | {f_stats['source_rate']} |
| **Išgalvoti, atmetimai** | {b['refusal_count']} iš {b['total']} | {f_stats['refusal_count']} iš {f_stats['total']} |
| **Vidutinis atsakymo laikas** | {b['avg_time']} s | {f_stats['avg_time']} s |
| **P95 atsakymo laikas** | {b['p95_time']} s | {f_stats['p95_time']} s |

##  Atsakymų palyginimo pavyzdžiai

{examples_md}

"""

with open("REPORT.md", "w", encoding="utf-8") as f:
    f.write(report_content)

print("Sėkmingai atliktas palyginimas ir sugeeruota REPORT.md ataskaita.")