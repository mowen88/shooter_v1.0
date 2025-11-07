import sys
import asyncio

# Disable audio preloading to avoid "failed to load resource" errors
async def custom_site():
    import embed
    
# Run custom setup
asyncio.create_task(custom_site())
