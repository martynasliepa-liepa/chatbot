import json
import os
import sys
import numpy as np
from dotenv import load_dotenv

# backend pridėjimas

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from backend.rag_engine import ask_chatbot
load_dotenv()

def evaluate_model(model_name: str, output_filename: str):
    with open("data/test_dataset.json", "r", encoding="utf-8") as f:
        test_data = json.load(f)
        results = []
        times = []
    print(f"Pradedamas testavimas su modeliu: {model_name} (Iš viso klausimų: {len(test_data)})")
    
    for item in test_data:
        q_id = item["id"]
        question = item["question"]
        print(f"[{q_id}/{len(test_data)}] Klausiama: {question[:50]}...")
        try:
            res = ask_chatbot(question=question, model_name=model_name)
            times.append(res["response_time_sec"])
            results.append({
                "id": q_id,
                "category": item["category"],
                "question": question,
                "expected_behavior": item["expected_behavior"],
                "model_answer": res["answer"],
                "retrieved_sources": res["sources"],
                "response_time_sec": res["response_time_sec"]
            })
        except Exception as e:
            print(f"Klaida klausime {q_id}: {e}")

    # laiko apskaičiavimas
    
    avg_time = round(float(np.mean(times)), 2) if times else 0
    p95_time = round(float(np.percentile(times, 95)), 2) if times else 0
    summary = {
        "model_name": model_name,
        "total_questions": len(test_data),
        "average_response_time_sec": avg_time,
        "p95_response_time_sec": p95_time,
        "results": results
    }

    os.makedirs("eval", exist_ok=True)
    output_path = os.path.join("eval", output_filename)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\nTestavimas baigtas! Rezultatai išsaugoti: {output_path}")
    print(f"Vidutinis atsakymo laikas: {avg_time} s | P95 laikas: {p95_time} s")

if __name__ == "__main__":
    base_model = os.getenv("LLM_MODEL_NAME", "qwen2.5:7b")
    evaluate_model(model_name=base_model, output_filename="base_model_results.json")