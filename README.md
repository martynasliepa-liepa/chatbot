# Elektroninei parduotuvei skirtas pokalbių robotas „TechNamai“ (RAG + Fine-Tuning)

Savarankiškai talpinama atvirojo kodo pokalbių robotas, skirtas el. parduotuvės vartotojams. Sistema padeda rasti prekes, atsako į DUK, pristatymo bei grąžinimo klausimus, remdamasi parduotuvės duomenų baze.

# Architektūra ir technologijos

- **Kalbos modelis (LLM): Qwen 2.5 (7B Instruct)** – pasirinktas dėl daugiakalbingumo palaikymo ir optimalaus dydžio (7B).
- **Modelio paleidimas: Ollama** – palaiko GGUF modelius ir veikia Docker konteineryje be jokių mokamų išorinių API.
- **Embeddings modelis: BAAI/bge-m3** – pasirinkta nes šis modelis, puikiai atpažįstanta lietuviškus terminus ir sinonimus.
- **Vektorinė duomenų bazė: Qdrant** – greita, lengvai per Docker paleidžiama duomenų bazė.
- **Fine-Tuning: Unsloth (QLoRA)** – ši biblioteka panaudota, nes padeda sumažinti sanaudas papildomai apmokant didelius kalbų modelius.
- **FastAPI + Streamlit** – FastAPI užtikrina spartų REST API su sesijos istorija, o Streamlit suteikia patogią vartotojo sąsają.

# Struktūra

- data/ – prekių katalogas (products.json), taisyklės (policies.md), mokymo duomenys (train_dataset.jsonl) ir testavimo duomenys(test_dataset.json).
- tuning/ – QLoRA apmokymo užrašinė (.ipynb), Modelfile apmokymo konfigūracija.
- backend/ – RAG variklis (rag_engine.py), duomenų indeksavimo skriptas (ingest.py) ir FastAPI serveris (api.py).
- frontend/ – Streamlit vartotojo sąsaja (app.py).
- eval/ – automatizuoto vertinimo skriptai (run_eval.py, compare_results.py) ir abiejų modelių testavimo rezultatai.

# Diegimo ir paleidimo instrukcija (Docker)

Reikalavimai:

- Docker DESKTOP
- Git
- ir bent 16 GB RAM kad tilptų modelis.
- IDE Visual Studio Code

Diegimas:

- Susikurkite naują aplakalą Visual Code Studio.
- Atsidarykite terminalą.
- Parsisiuskite repozitorija iš Git įvedę komanda termianle:
git clone https://github.com/martynasliepa-liepa/chatbot  

- ir eikite į pagridinti aplakalą su komanda :
cd chatbot

- Atsisiuskite Fine tune modeli iš google disko adresas:
https://drive.google.com/file/d/16Bssr4fnUnpH0shC96-hKd_pUBE9-UTe/view?usp=sharing

- Sukurkite .env failą  galima tiesiog pervadinti example failą -- .env.example --> .env
- Perkelkite atsisiustą failą Qwen2.5-7B-Instruct.Q4_K_M.gguf į /tuned aplankalą (pvz. tuning/Qwen2.5-7B-Instruct.Q4_K_M.gguf).
- Užkrauname i Docker su komanda teriminale:
docker-compose up --build -d

- Diegiame vektorių modelį su komanda:
docker exec -it eshop-ollama ollama pull bge-m3

- Apmokyto modelio sukūrimas su komanda:
docker exec -it eshop-ollama ollama create technamai-bot -f /tuning/Modelfile

- Užpildome RAG duomenų bazę su komanda:
docker exec -it eshop-backend python backend/ingest.py

- Komanda sistemos paleidimui:
docker-compose up -d

- Vartotojo sąsaja galiam pasiekti per : http://localhost:8501
- Komanda sistemos sutabdymui:
docker-compose stop

- Sistemos sustabdymas ir konteinėriu ištrinimas:
 docker-compose down

# Base modelio ir Tuned modelio palyginimas ir testavimas

- Modelių palyginimo informacija galiam rasti 
REPORT.md

- Testai su 50 klausimų atlikti su Base ir Tuned modeliu Juos galima rasti:
eval/base_model_results.json ir eval/finetuned_model_results.json

# Youtube

- Tumpas chatbot testas youtube:
https://youtu.be/TyDREbCUtZ0