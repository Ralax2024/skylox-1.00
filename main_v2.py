#!/usr/bin/env python3
"""
SKYLOX 1.00 — MAIN GAME ENGINE v2.0
Complete game platform with Archive.org integration and moderation system
"""

import sys
import os
import asyncio
import logging
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(name)s - %(levelname)s: %(message)s'
)
logger = logging.getLogger("SKYLOX")

# Import systems
try:
    from economy_v2 import (
        NubixEconomyManager, ArchiveUploader, ItemCategory, ItemRarity,
        MarketplaceItem, NubixTransaction
    )
    from moderation import ModerationSystem, UploadStatus, ModerationReason
except ImportError:
    logger.warning("Could not import some modules - running in demo mode")

# ============================================================================
# GAME ENGINE ENUMS & STRUCTURES
# ============================================================================

class GameState(Enum):
    INITIALIZING = "initializing"
    LOADING = "loading"
    MENU = "menu"
    INGAME = "ingame"
    SOCIAL = "social"
    EDITOR = "editor"
    MARKETPLACE = "marketplace"
    MODERATION = "moderation"
    PAUSE = "pause"
    SHUTDOWN = "shutdown"

@dataclass
class PlayerProfile:
    """Player profile structure"""
    player_id: str
    username: str
    avatar_url: str
    bio: str
    nubix_balance: float = 1000.0
    level: int = 1
    experience: int = 0
    created_at: str = None
    uploads: list = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
        if self.uploads is None:
            self.uploads = []

@dataclass
class GameWorld:
    """Game world definition"""
    world_id: str
    name: str
    description: str
    max_players: int
    current_players: int = 0
    terrain_seed: int = 42
    is_persistent: bool = True

# ============================================================================
# MAIN GAME ENGINE
# ============================================================================

class SkyloxEngine:
    """Main Skylox 1.00 Game Engine with Archive + Moderation"""
    
    def __init__(self, archive_access_key: str = None, archive_secret_key: str = None):
        self.state = GameState.INITIALIZING
        self.logger = logging.getLogger("SkyloxEngine")
        
        # Archive.org setup
        if archive_access_key and archive_secret_key:
            self.archive_uploader = ArchiveUploader(archive_access_key, archive_secret_key)
            self.logger.info("✅ Archive.org configured")
        else:
            self.archive_uploader = None
            self.logger.warning("⚠️  Archive.org not configured (uploads will fail)")
        
        # Initialize economy with archive
        self.economy = NubixEconomyManager(archive_uploader=self.archive_uploader)
        
        # Initialize moderation system
        self.moderation = ModerationSystem(admin_id="Ralax2024")
        
        # Player data
        self.players = {}
        self.current_player = None
        self.current_world = None
        
        # Worlds
        self.worlds = {}
        self.world_manager = WorldManager()
        
        self.is_running = False
        self.frame_count = 0
        self.fps = 60
    
    async def initialize(self):
        """Initialize all systems"""
        self.logger.info("🚀 SKYLOX 1.00 — Initializing...")
        self.state = GameState.LOADING
        
        try:
            # Create default worlds
            await self.world_manager.create_world("world_main", "Prime World", max_players=1000)
            await self.world_manager.create_world("world_social", "Social Hub", max_players=500)
            
            self.logger.info("✅ Initialization complete!")
            self.state = GameState.MENU
            
        except Exception as e:
            self.logger.error(f"Initialization failed: {e}")
            self.state = GameState.SHUTDOWN
            raise
    
    async def create_player(self, username: str):
        """Create new player"""
        player_id = f"player_{len(self.players)}"
        
        profile = PlayerProfile(
            player_id=player_id,
            username=username,
            avatar_url="default",
            bio=f"Welcome to {username}'s profile!"
        )
        
        self.players[player_id] = profile
        
        # Create wallet
        await self.economy.create_wallet(player_id)
        
        self.current_player = profile
        self.logger.info(f"Player created: {username}")
        return profile
    
    # ===================== UPLOAD & MARKETPLACE =====================
    
    async def player_upload_avatar(self, player_id: str, avatar_name: str,
                                   price: float, file_data: bytes,
                                   description: str = "") -> dict:
        """Player uploads avatar to Archive and marketplace"""
        
        if not self.archive_uploader:
            return {"success": False, "error": "Archive uploader not configured"}
        
        self.logger.info(f"Processing avatar upload: {avatar_name} by {player_id}")
        
        # Upload to Archive + create listing
        result = await self.economy.upload_and_list_item(
            seller_id=player_id,
            item_name=avatar_name,
            price=price,
            category=ItemCategory.AVATAR,
            rarity=ItemRarity.RARE,
            file_data=file_data,
            file_type="avatar",
            description=description
        )
        
        if not result["success"]:
            return result
        
        # Submit to moderation
        listing = result["listing"]
        upload_id = await self.moderation.submit_upload(
            player_id=player_id,
            item_name=avatar_name,
            archive_url=result["archive_url"],
            archive_identifier=result["listing"].archive_identifier,
            file_type="avatar",
            listing_id=listing.listing_id
        )
        
        # Track upload
        if player_id in self.players:
            self.players[player_id].uploads.append({
                "upload_id": upload_id,
                "listing_id": listing.listing_id,
                "type": "avatar",
                "status": "PENDING_MODERATION"
            })
        
        return {
            "success": True,
            "upload_id": upload_id,
            "listing_id": listing.listing_id,
            "status": "PENDING_MODERATION",
            "archive_url": result["archive_url"],
            "message": "Your avatar has been submitted for moderation!"
        }
    
    async def player_upload_game(self, player_id: str, game_name: str,
                                 price: float, file_data: bytes,
                                 description: str = "") -> dict:
        """Player uploads game to Archive and marketplace"""
        
        if not self.archive_uploader:
            return {"success": False, "error": "Archive uploader not configured"}
        
        self.logger.info(f"Processing game upload: {game_name} by {player_id}")
        
        # Upload to Archive + create listing
        result = await self.economy.upload_and_list_item(
            seller_id=player_id,
            item_name=game_name,
            price=price,
            category=ItemCategory.GAME,
            rarity=ItemRarity.RARE,
            file_data=file_data,
            file_type="game",
            description=description
        )
        
        if not result["success"]:
            return result
        
        # Submit to moderation
        listing = result["listing"]
        upload_id = await self.moderation.submit_upload(
            player_id=player_id,
            item_name=game_name,
            archive_url=result["archive_url"],
            archive_identifier=result["listing"].archive_identifier,
            file_type="game",
            listing_id=listing.listing_id
        )
        
        # Track upload
        if player_id in self.players:
            self.players[player_id].uploads.append({
                "upload_id": upload_id,
                "listing_id": listing.listing_id,
                "type": "game",
                "status": "PENDING_MODERATION"
            })
        
        return {
            "success": True,
            "upload_id": upload_id,
            "listing_id": listing.listing_id,
            "status": "PENDING_MODERATION",
            "archive_url": result["archive_url"],
            "message": "Your game has been submitted for moderation!"
        }
    
    # ===================== MODERATION (ADMIN ONLY) =====================
    
    async def admin_get_pending_uploads(self, admin_id: str) -> dict:
        """Admin: Get pending uploads for review"""
        
        if admin_id not in self.moderation.moderators:
            return {"success": False, "error": "Not a moderator"}
        
        pending = await self.moderation.get_pending_uploads(limit=20)
        
        return {
            "success": True,
            "count": len(pending),
            "uploads": pending
        }
    
    async def admin_approve_upload(self, admin_id: str, upload_id: str,
                                   notes: str = "") -> dict:
        """Admin: Approve an upload"""
        
        if admin_id not in self.moderation.moderators:
            return {"success": False, "error": "Not a moderator"}
        
        result = await self.moderation.approve_upload(upload_id, admin_id, notes)
        
        if result["success"]:
            # Make listing public
            upload = self.moderation.uploads[upload_id]
            listing_id = upload["listing_id"]
            await self.economy.approve_listing(listing_id)
            
            # Notify creator
            self.logger.info(f"✅ Upload approved and made public: {upload_id}")
        
        return result
    
    async def admin_reject_upload(self, admin_id: str, upload_id: str,
                                  reason: str, notes: str = "") -> dict:
        """Admin: Reject an upload"""
        
        if admin_id not in self.moderation.moderators:
            return {"success": False, "error": "Not a moderator"}
        
        try:
            moderation_reason = ModerationReason[reason.upper()]
        except KeyError:
            moderation_reason = ModerationReason.OTHER
        
        result = await self.moderation.reject_upload(upload_id, admin_id, moderation_reason, notes)
        
        if result["success"]:
            # Hide listing
            upload = self.moderation.uploads[upload_id]
            listing_id = upload["listing_id"]
            await self.economy.reject_listing(listing_id)
            
            self.logger.info(f"❌ Upload rejected: {upload_id}")
        
        return result
    
    async def admin_get_moderation_dashboard(self, admin_id: str) -> dict:
        """Admin: Get complete moderation dashboard"""
        
        if admin_id not in self.moderation.moderators:
            return {"success": False, "error": "Not a moderator"}
        
        dashboard = await self.moderation.get_moderation_dashboard()
        stats = await self.moderation.get_moderation_stats()
        
        return {
            "success": True,
            "dashboard": dashboard,
            "stats": {
                "total_uploads": stats.total_uploads,
                "total_reviews": stats.total_reviews,
                "total_approved": stats.total_approved,
                "total_rejected": stats.total_rejected,
                "approval_rate": f"{stats.approval_rate * 100:.1f}%",
                "average_review_time": f"{stats.average_review_time_minutes:.1f} minutes"
            }
        }
    
    # ===================== MARKETPLACE =====================
    
    async def search_marketplace(self, category: str = None, rarity: str = None) -> dict:
        """Search approved marketplace items"""
        
        try:
            item_category = ItemCategory[category.upper()] if category else None
            item_rarity = ItemRarity[rarity.upper()] if rarity else None
        except KeyError:
            item_category = None
            item_rarity = None
        
        results = await self.economy.search_marketplace(item_category, item_rarity)
        
        return {
            "success": True,
            "count": len(results),
            "items": [
                {
                    "listing_id": item.listing_id,
                    "name": item.item_name,
                    "type": item.item_type,
                    "price": item.price,
                    "rarity": item.rarity.value,
                    "creator": item.seller_id,
                    "archive_url": item.download_url,
                    "rating": len(item.ratings)
                }
                for item in results
            ]
        }
    
    async def buy_marketplace_item(self, buyer_id: str, listing_id: str) -> dict:
        """Buy item from marketplace"""
        
        success, transaction = await self.economy.purchase_item(buyer_id, listing_id)
        
        if success:
            return {
                "success": True,
                "transaction_id": transaction.transaction_id,
                "message": f"Purchase complete! Item is now in your library.",
                "download_url": self.moderation.uploads[
                    next(u["upload_id"] for u in self.moderation.uploads.values() 
                         if u.get("listing_id") == listing_id)
                ].get("archive_url", "")
            }
        else:
            return {"success": False, "error": "Purchase failed"}
    
    # ===================== UTILITY =====================
    
    async def join_world(self, world_id: str) -> bool:
        """Join game world"""
        if world_id not in self.world_manager.worlds:
            return False
        
        if not self.current_player:
            return False
        
        await self.world_manager.spawn_player(self.current_player.player_id, world_id)
        self.current_world = self.world_manager.worlds[world_id]
        
        self.state = GameState.INGAME
        self.logger.info(f"Player joined world: {self.current_world.name}")
        return True
    
    async def update(self, delta_time: float):
        """Game loop update"""
        self.frame_count += 1
    
    async def shutdown(self):
        """Shutdown engine"""
        self.logger.info("Shutting down Skylox...")
        self.state = GameState.SHUTDOWN
        self.is_running = False
        self.logger.info("✅ Skylox shutdown complete")

# ============================================================================
# WORLD MANAGER
# ============================================================================

class WorldManager:
    """Manages game worlds"""
    
    def __init__(self):
        self.worlds = {}
        self.logger = logging.getLogger("WorldManager")
    
    async def create_world(self, world_id: str, name: str, max_players: int = 100):
        """Create world"""
        world = GameWorld(
            world_id=world_id,
            name=name,
            description=f"Welcome to {name}",
            max_players=max_players
        )
        self.worlds[world_id] = world
        self.logger.info(f"World created: {name}")
        return world
    
    async def spawn_player(self, player_id: str, world_id: str):
        """Spawn player in world"""
        if world_id in self.worlds:
            self.worlds[world_id].current_players += 1

# ============================================================================
# MAIN GAME LOOP
# ============================================================================

async def run_game():
    """Main game loop"""
    
    # Initialize engine (with your Archive.org credentials)
    engine = SkyloxEngine(
        archive_access_key=os.getenv("ARCHIVE_ACCESS_KEY"),
        archive_secret_key=os.getenv("ARCHIVE_SECRET_KEY")
    )
    
    try:
        await engine.initialize()
        
        # Create player
        await engine.create_player("DemoPlayer")
        
        # Join world
        await engine.join_world("world_main")
        
        # Simulate upload
        demo_avatar_data = b"<fake 3d model data>"
        upload_result = await engine.player_upload_avatar(
            player_id=engine.current_player.player_id,
            avatar_name="Demo Avatar",
            price=100.0,
            file_data=demo_avatar_data,
            description="A demo avatar for testing"
        )
        
        print("\n" + "="*70)
        print("UPLOAD RESULT:")
        print("="*70)
        print(f"Status: {upload_result['status']}")
        print(f"Upload ID: {upload_result['upload_id']}")
        print(f"Listing ID: {upload_result['listing_id']}")
        print(f"Message: {upload_result['message']}")
        
        # Admin dashboard
        dashboard = await engine.admin_get_moderation_dashboard("Ralax2024")
        print("\n" + "="*70)
        print("MODERATION DASHBOARD:")
        print("="*70)
        print(f"Pending uploads: {dashboard['dashboard']['queue_stats']['pending']}")
        print(f"Flagged uploads: {dashboard['dashboard']['queue_stats']['flagged']}")
        print(f"Appeals: {dashboard['dashboard']['queue_stats']['appeals']}")
        
        # Approve upload
        approve_result = await engine.admin_approve_upload(
            "Ralax2024",
            upload_result['upload_id'],
            "Looks good!"
        )
        print("\n✅ Upload approved!")
        
        # Search marketplace
        marketplace = await engine.search_marketplace()
        print(f"\nApproved items in marketplace: {marketplace['count']}")
        
        await engine.shutdown()
        
    except Exception as e:
        logger.error(f"Engine error: {e}", exc_info=True)
    finally:
        await engine.shutdown()

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════════════════╗
    ║                                                                          ║
    ║           🚀 SKYLOX 1.00 — Complete Game Platform v2.0 🚀              ║
    ║                                                                          ║
    ║  Archive.org Integration • Content Moderation • Marketplace            ║
    ║                                                                          ║
    ║                         Starting engine...                               ║
    ║                                                                          ║
    ╚══════════════════════════════════════════════════════════════════════════╝
    """)
    
    asyncio.run(run_game())
