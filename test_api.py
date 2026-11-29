import httpx
import asyncio

async def test():
    async with httpx.AsyncClient() as c:
        r = await c.post('http://127.0.0.1:4000/prospect-discovery', json={'query': 'Football lovers in Washington DC in USA'})
        print(r.status_code, r.json())

asyncio.run(test())