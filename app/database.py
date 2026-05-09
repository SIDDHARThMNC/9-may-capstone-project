from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import settings

client: AsyncIOMotorClient = None


async def connect_db():
    """Connect to MongoDB."""
    global client
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    await client.admin.command("ping")
    print(f"✅ Connected to MongoDB: {settings.MONGODB_URI}")


async def close_db():
    """Close MongoDB connection."""
    global client
    if client:
        client.close()
        print("🔌 MongoDB connection closed")


def get_database() -> AsyncIOMotorDatabase:
    """Return the database instance."""
    return client[settings.DB_NAME]
