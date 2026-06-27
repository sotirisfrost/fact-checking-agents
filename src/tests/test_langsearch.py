import asyncio

from src.mcp.server import langsearch_web_search


async def test_search():
    results = await langsearch_web_search("Trump wants greenland", 3)

    for r in results:
        print("Title:", r.article_name)
        print("URL:", r.url)
        print("Published:", r.date_published)
        print("Summary:", r.article_summary)
        print("-" * 50)
if __name__ == '__main__':
    asyncio.run(test_search())