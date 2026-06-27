import json, csv
import os
import sqlite3
import numpy as np
import faiss
from openai import OpenAI
from dotenv import load_dotenv
from langdetect import detect

FEVER_FILE = "../data/fever/fever_metadata.db"
EDMO_FILE = "../data/edmo/edmo_metadata.db"
CLAIM_REVIEW_FILE = "../data/claim_review/claim_review_metadata.db"

FEVER_JSON_FILE = "../train_processed.jsonl"
EDMO_CSV_FILE = "../fact-checks.csv"
CLAIM_REVIEW_JSON_FILE = "../claim_reviews.json"

FAISS_INDEX_FILE = "../data/fever/fever_faiss.index"
EDMO_INDEX_FILE = "../data/edmo/edmo_faiss.index"
CLAIM_REVIEW_INDEX_FILE = "../data/claim_review/claim_review_faiss.index"
faiss_index = None

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
def init_faiss_index(vector_dim : int):
    """
    Initializes faiss index with the vector dimension from the given embedding model.
    Is called only on the first embedding vector, since each run is expected to run with the same embedding model.
    """
    base_index = faiss.IndexFlatIP(vector_dim)
    index = faiss.IndexIDMap(base_index) # wrap base_index inside IndexIDMap in order to use add_with_ids()

    print(index.is_trained)
    return index

def build_faiss_index(data, vector_id : int):
    """
    FAISS indexing.
    This function:
      - constructs embedding text
      - generates embedding
      - insert vector into FAISS using vector_id
    """
    global faiss_index
    embedding_text = f"Claim: {data}"  #embedding_text = f"Claim: {data['Claims']}\nSummary: {data['Summary']}" for edmo claim,summary was used, for fever claim,evidence.
    embedding_vector = openai_embed_text(embedding_text)

    # faiss expects (number_of_vectors, vector_dimension), so I reshape it to (1,vector_dimension) because one vector is added each time
    vector = np.array(embedding_vector, dtype="float32").reshape(1, -1)

    # Normalize for cosine similarity, faiss.IndexFlatIP is inner product, so must normalize.
    faiss.normalize_L2(vector)

    if faiss_index is None:
        faiss_index = init_faiss_index(vector.shape[1])

    faiss_index.add_with_ids(vector, np.array([vector_id], dtype="int64"))


def openai_embed_text(embedding_text):
    try:
        response = client.embeddings.create(
            input=embedding_text,
            model="text-embedding-3-small"
        )
        return response.data[0].embedding
    except Exception as e:
        raise RuntimeError(f"Embedding failed: {e}")


# def read_fever_data():
#     with sqlite3.connect(FEVER_FILE) as conn:
#         cursor = conn.cursor()
#         with open(FEVER_JSON_FILE, encoding="utf8") as fever_data:
#             vector_id = 0
#             for line in fever_data:
#                 print(f"Processing record {vector_id}")
#                 data = json.loads(line)
#                 verdict = data["label"].lower() # FEVER verdicts are stored lower-case. Mapping may be applied later for ClaimReview
#                 claim = data["claim"]
#                 evidence = data["evidence"]
#                 source_dataset = "fever"
#                 build_faiss_index(data, vector_id)
#                 cursor.execute(
#                     """
#                     INSERT INTO fever_metadata (id, verdict, claim, evidence, source_dataset)
#                     VALUES (?, ?, ?, ?, ?)
#                     """,
#                     (vector_id, verdict, claim, evidence, source_dataset)
#                 )
#                 vector_id += 1
#
#         faiss.write_index(faiss_index, FAISS_INDEX_FILE)

# def read_edmo_data():
#     with sqlite3.connect(EDMO_FILE) as conn:
#         cursor = conn.cursor()
#         with open(EDMO_CSV_FILE, "r", encoding="utf-8-sig", newline="") as edmo_data:
#             reader = csv.DictReader(edmo_data)
#             print(reader.fieldnames)
#             vector_id = 0
#             for line in reader:
#                 print(f"Processing record {vector_id}")
#                 data = line
#                 verdict = line["Headline"]
#                 claim = line["Claims"]
#                 summary = line["Summary"]
#                 URL = line["URL"]
#                 source_dataset = "edmo"
#                 build_faiss_index(data, vector_id)
#                 cursor.execute(
#                     """
#                     INSERT INTO edmo_metadata (id, verdict, claim, summary, URL, source_dataset)
#                     VALUES (?, ?, ?, ?, ?, ?)
#                     """,
#                     (vector_id, verdict, claim, summary, URL, source_dataset)
#                 )
#                 vector_id += 1
#
#         faiss.write_index(faiss_index, EDMO_INDEX_FILE)

def read_claim_review_data():
    with sqlite3.connect(CLAIM_REVIEW_FILE) as conn:
        cursor = conn.cursor()

        with open(CLAIM_REVIEW_JSON_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)


        vector_id = 0

        verdict_map = {
            "credible": "SUPPORTS",
            "mostly_credible": "SUPPORTS",
            "not_credible": "REFUTES",
            "uncertain": "NOT ENOUGH INFO",
            "not_verifiable": "NOT ENOUGH INFO",
            "check_me": "NOT ENOUGH INFO",
        }


        for record in data:
            lang = record["fact_checker"]["language"]
            if lang not in ("English", "Greek"):
                continue
            claim = " ".join(record["claim_text"])
            try:
                claim_lang = detect(claim)
            except:
                claim_lang = "unknown"
            if claim_lang not in ("en", "el"):
                continue
            raw_verdict = record["label"]
            verdict = verdict_map.get(raw_verdict, "NOT ENOUGH INFO")
            URL = record["review_url"]
            fact_checker = record["fact_checker"]["name"]
            source_dataset = "claimreview"
            print(f"[{vector_id}] {lang} | {verdict} | {claim[:80]}...")

            build_faiss_index(claim,vector_id)
            cursor.execute(
                """
                INSERT INTO claim_review_metadata (id, verdict, claim, URL, fact_checker, source_dataset)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (vector_id, verdict, claim, URL, fact_checker, source_dataset)
            )


            vector_id += 1
    faiss.write_index(faiss_index, CLAIM_REVIEW_INDEX_FILE)


def sanity_check():
    with sqlite3.connect(CLAIM_REVIEW_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM claim_review_metadata")
        rows = cursor.fetchall()

        if rows:
            print(f"Sanity check OK: {len(rows)} rows found")

        index = faiss.read_index("../data/claim_review/claim_review_faiss.index")
        print("Vectors in index:", index.ntotal)

        assert index.ntotal == len(rows)

        k = 5

        claim = "U.S. Capitol Police Officer Brian Sicknick died after being struck with a fire"

        embedding_vector = openai_embed_text(claim)
        embedding_vector = np.array(embedding_vector, dtype="float32").reshape(1, -1)

        faiss.normalize_L2(embedding_vector)

        distances, index_ids  = index.search(embedding_vector, k)
        for (distance, idx) in zip(distances[0], index_ids[0]):
            cursor.execute("SELECT claim, verdict FROM claim_review_metadata WHERE id = ? ", (int(idx),))
            row = cursor.fetchone()
            print(row[0],row[1])


# def analyze_claimreview_dataset():
#     unique_labels = set()
#     language_counts = {}
#
#     with open(CLAIM_REVIEW_JSON_FILE, "r", encoding="utf8") as f:
#         data = json.load(f)
#
#         for record in data:
#             unique_labels.add(record.get("label", "").strip())
#
#             lang = record.get("fact_checker", {}).get("language", "unknown")
#
#             if lang not in language_counts:
#                 language_counts[lang] = 0
#             language_counts[lang] += 1
#
#     print("Unique labels:", unique_labels)
#     print("Total fact checks:", len(data))
#     print("Language distribution:")
#
#     # Pretty print languages
#     for lang, count in language_counts.items():
#         print(f" - {lang}: {count}")
#
#     # Optional: explicitly display English & Greek counts
#     print("\nEnglish fact checks:", language_counts.get("English", 0))
#     print("Greek fact checks:", language_counts.get("Greek", 0))
#
# #
# def count_fever_labels():
#     unique_labels = set()
#     total = 0
#
#     with open(FEVER_JSON_FILE, "r", encoding="utf8") as f:
#         for line in f:
#             total += 1
#             record = json.loads(line)
#             unique_labels.add(record["label"])
#
#     print("Unique FEVER labels:", unique_labels)
#     print("Total FEVER records:", total)

def validate_openai_client():
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not set.")

    try:
        # cheap sanity call
        client.embeddings.create(
            input="ping",
            model="text-embedding-3-small"
        )
    except Exception as e:
        raise RuntimeError(
            f"OpenAI embedding test failed. Check API key / credits.\n{e}"
        )


if __name__ == '__main__':
    client = OpenAI(api_key=OPENAI_API_KEY)
    validate_openai_client()
    # read_edmo_data()
    sanity_check()
    #analyze_claimreview_dataset()
    #count_fever_labels()
    # read_claim_review_data()

