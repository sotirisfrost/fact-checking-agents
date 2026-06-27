from src.mcp.chains.entity_extraction import EntityExtractionChain

if __name__ == "__main__":
    extractor = EntityExtractionChain(
        domain_synonyms={
            "vaccines": "Vaccines",
            "vaccine": "Vaccine",
            "covid-19": "COVID-19",
            "pfizer": "Pfizer",
            "moderna": "Moderna",
        }
    )

    claims = [
        "Vaccines from Pfizer cause autism, claims a viral post.",
        'The "World Health Organization" warned about misinformation regarding COVID-19 vaccines.',
        "Donald Trump said wind turbines cause cancer.",
    ]

    for claim in claims:
        entities = extractor.extract(claim)
        print("\nClaim:", claim)
        print("Extracted entities:", [e.text for e in entities])

# python -m src.tests.test_entity_retrieval
