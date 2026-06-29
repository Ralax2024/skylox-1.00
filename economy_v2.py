#!/usr/bin/env python3
"""
SKYLOX NUBIX ECONOMY SYSTEM v2.0
Complete in-game economy: currency, marketplace, transactions, seasonal passes
Archive.org API integration for asset commerce with moderation
"""

import logging
import asyncio
import uuid
import requests
import base64
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from enum import Enum

logger = logging.getLogger("NubixEconomy")

# ============================================================================
# NUBIX DATA STRUCTURES
# ============================================================================

class TransactionType(Enum):
    PLAYER_TRANSFER = "player_transfer"
    MARKETPLACE_BUY = "marketplace_buy"
    MARKETPLACE_SELL = "marketplace_sell"
    PASS_PURCHASE = "pass_purchase"
    REWARD = "reward"
    DAILY_LOGIN = "daily_login"
    ACHIEVEMENT = "achievement"
    CLAN_TAX = "clan_tax"
    CLAN_TREASURY = "clan_treasury"

class ItemRarity(Enum):
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"

class ItemCategory(Enum):
    AVATAR = "avatar"
    COSMETIC = "cosmetic"
    GAME = "game"
    WORLD = "world"
    WEAPON = "weapon"
    ARMOR = "armor"
    ACCESSORY = "accessory"
    EMOTE = "emote"
    VEHICLE = "vehicle"

@dataclass
class NubixTransaction:
    """Nubix currency transaction"""
    transaction_id: str
    from_player: Optional[str]  # None for system rewards
    to_player: str
    amount: float
    transaction_type: TransactionType
    description: str = ""
    related_item_id: Optional[str] = None
    status: str = "completed"  # completed, pending, failed
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()

@dataclass
class PlayerWallet:
    """Player Nubix wallet"""
    player_id: str
    balance: float = 1000.0  # Starting balance
    lifetime_earned: float = 0.0
    lifetime_spent: float = 0.0
    daily_earnings: float = 0.0
    last_daily_reward: Optional[str] = None
    transaction_history: List[NubixTransaction] = field(default_factory=list)
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class MarketplaceItem:
    """Marketplace item listing"""
    listing_id: str
    item_id: str
    item_name: str
    item_type: str
    seller_id: str
    price: float  # In Nubix
    rarity: ItemRarity
    description: str
    thumbnail_url: str
    download_url: str  # Archive.org URL
    category: ItemCategory
    stats: Dict[str, float] = field(default_factory=dict)
    copies_available: int = 1
    copies_sold: int = 0
    featured: bool = False
    is_bundle: bool = False
    bundle_items: List[str] = field(default_factory=list)
    listed_at: str = None
    expires_at: Optional[str] = None
    views: int = 0
    favorites: int = 0
    ratings: List[Tuple[int, str]] = field(default_factory=list)  # (score, review)
    is_approved: bool = False  # Must be approved by moderator
    archive_identifier: str = ""  # Archive.org identifier
    
    def __post_init__(self):
        if self.listed_at is None:
            self.listed_at = datetime.now().isoformat()

@dataclass
class MarketplaceTransaction:
    """Marketplace purchase transaction"""
    transaction_id: str
    buyer_id: str
    seller_id: str
    listing_id: str
    item_id: str
    item_name: str
    price: float
    quantity: int = 1
    total_price: float = None
    commission_fee: float = 0.0
    seller_receives: float = 0.0
    status: str = "completed"
    purchased_at: str = None
    delivery_time: str = None
    review: Optional[str] = None
    rating: Optional[int] = None
    
    def __post_init__(self):
        if self.total_price is None:
            self.total_price = self.price * self.quantity
        if self.purchased_at is None:
            self.purchased_at = datetime.now().isoformat()

@dataclass
class SeasonPass:
    """Seasonal battle pass"""
    season_id: str
    name: str
    season_number: int
    description: str
    price: float  # In Nubix
    premium_price: float  # Premium tier price
    start_date: str
    end_date: str
    max_level: int = 100
    free_rewards: List[Dict] = field(default_factory=list)
    premium_rewards: List[Dict] = field(default_factory=list)
    total_nubix_from_pass: float = 0.0
    icon_url: str = None
    theme: str = "default"
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class PlayerSeasonPass:
    """Player progress in season pass"""
    pass_progress_id: str
    player_id: str
    season_id: str
    has_premium: bool = False
    current_level: int = 0
    current_xp: int = 0
    xp_to_next_level: int = 1000
    rewards_claimed: List[int] = field(default_factory=list)
    purchased_at: str = None
    
    def __post_init__(self):
        if self.purchased_at is None:
            self.purchased_at = datetime.now().isoformat()

@dataclass
class DailyShop:
    """Daily rotating shop"""
    shop_id: str
    listings: List[MarketplaceItem] = field(default_factory=list)
    rotation_time: str = None
    is_active: bool = True
    featured_item: Optional[str] = None
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

# ============================================================================
# ARCHIVE.ORG UPLOADER
# ============================================================================

class ArchiveUploader:
    """Manages uploads to Internet Archive"""
    
    def __init__(self, access_key: str, secret_key: str):
        self.access_key = access_key
        self.secret_key = secret_key
        self.archive_url = "https://s3.us.archive.org"
        self.logger = logging.getLogger("ArchiveUploader")
    
    async def upload_avatar(self, player_id: str, avatar_name: str, file_data: bytes) -> dict:
        """Upload avatar to Archive.org"""
        
        identifier = f"skylox-avatar-{player_id}-{avatar_name.lower().replace(' ', '-')}-{uuid.uuid4().hex[:8]}"
        file_path = f"{avatar_name}.glb"
        
        metadata = {
            "mediatype": "3d",
            "collection": "skylox_avatars",
            "title": f"Skylox Avatar - {avatar_name} by {player_id}",
            "description": f"Custom 3D avatar created by {player_id} for Skylox",
            "creator": player_id,
            "date": datetime.now().isoformat(),
            "subject": "skylox avatar 3d-model",
            "licenseurl": "http://creativecommons.org/licenses/by/4.0/",
            "scanner": "Skylox Platform v1.0",
            "source": "Skylox 1.00",
        }
        
        upload_url = f"{self.archive_url}/{identifier}/{file_path}"
        
        auth_string = f"{self.access_key}:{self.secret_key}"
        auth_encoded = base64.b64encode(auth_string.encode()).decode()
        
        headers = {
            "Authorization": f"Basic {auth_encoded}",
            "x-amz-acl": "public-read",
        }
        
        for key, value in metadata.items():
            headers[f"x-archive-meta-{key}"] = str(value)
        
        try:
            response = requests.put(
                upload_url,
                data=file_data,
                headers=headers,
                timeout=60
            )
            
            if response.status_code in [200, 201]:
                download_url = f"https://archive.org/download/{identifier}/{file_path}"
                self.logger.info(f"Avatar uploaded: {identifier}")
                return {
                    "success": True,
                    "identifier": identifier,
                    "download_url": download_url,
                    "archive_url": f"https://archive.org/details/{identifier}"
                }
            else:
                self.logger.error(f"Upload failed: {response.status_code}")
                return {"success": False, "error": f"HTTP {response.status_code}"}
        
        except Exception as e:
            self.logger.error(f"Upload error: {e}")
            return {"success": False, "error": str(e)}
    
    async def upload_game(self, creator_id: str, game_name: str, file_data: bytes) -> dict:
        """Upload game to Archive.org"""
        
        identifier = f"skylox-game-{creator_id}-{game_name.lower().replace(' ', '-')}-{uuid.uuid4().hex[:8]}"
        file_path = f"{game_name}.zip"
        
        metadata = {
            "mediatype": "software",
            "collection": "skylox_games",
            "title": f"{game_name} - by {creator_id}",
            "description": f"Indie game created with Skylox by {creator_id}",
            "creator": creator_id,
            "date": datetime.now().isoformat(),
            "subject": "skylox game indie",
            "licenseurl": "http://creativecommons.org/licenses/by/4.0/",
            "scanner": "Skylox Platform v1.0",
        }
        
        upload_url = f"{self.archive_url}/{identifier}/{file_path}"
        auth_string = f"{self.access_key}:{self.secret_key}"
        auth_encoded = base64.b64encode(auth_string.encode()).decode()
        
        headers = {
            "Authorization": f"Basic {auth_encoded}",
            "x-amz-acl": "public-read",
        }
        
        for key, value in metadata.items():
            headers[f"x-archive-meta-{key}"] = str(value)
        
        try:
            response = requests.put(
                upload_url,
                data=file_data,
                headers=headers,
                timeout=60
            )
            
            if response.status_code in [200, 201]:
                download_url = f"https://archive.org/download/{identifier}/{file_path}"
                self.logger.info(f"Game uploaded: {identifier}")
                return {
                    "success": True,
                    "identifier": identifier,
                    "download_url": download_url,
                    "archive_url": f"https://archive.org/details/{identifier}"
                }
            else:
                return {"success": False, "error": f"HTTP {response.status_code}"}
        
        except Exception as e:
            self.logger.error(f"Upload error: {e}")
            return {"success": False, "error": str(e)}

# ============================================================================
# NUBIX ECONOMY MANAGER
# ============================================================================

class NubixEconomyManager:
    """Main Nubix economy system with Archive integration"""
    
    # Economy constants
    STARTING_BALANCE = 1000.0
    DAILY_LOGIN_REWARD = 100.0
    SKYALOX_COMMISSION_PERCENT = 0.10  # 10% commission on sales
    MIN_TRANSFER_AMOUNT = 1.0
    MAX_TRANSFER_AMOUNT = 100000.0
    
    def __init__(self, archive_uploader: Optional[ArchiveUploader] = None):
        self.wallets: Dict[str, PlayerWallet] = {}
        self.transactions: List[NubixTransaction] = []
        self.marketplace_listings: Dict[str, MarketplaceItem] = {}
        self.marketplace_transactions: List[MarketplaceTransaction] = []
        self.season_passes: Dict[str, SeasonPass] = {}
        self.player_season_passes: Dict[str, PlayerSeasonPass] = {}
        self.daily_shops: Dict[str, DailyShop] = {}
        self.archive_uploader = archive_uploader
        
        self.total_circulation = 0.0
        self.logger = logging.getLogger("NubixEconomy")
    
    # ===================== WALLET MANAGEMENT =====================
    
    async def create_wallet(self, player_id: str) -> PlayerWallet:
        """Create player wallet"""
        wallet = PlayerWallet(
            player_id=player_id,
            balance=self.STARTING_BALANCE
        )
        
        self.wallets[player_id] = wallet
        self.total_circulation += self.STARTING_BALANCE
        
        self.logger.info(f"Wallet created for {player_id}: {self.STARTING_BALANCE} Nubix")
        return wallet
    
    async def get_wallet(self, player_id: str) -> Optional[PlayerWallet]:
        """Get player wallet"""
        if player_id not in self.wallets:
            return await self.create_wallet(player_id)
        return self.wallets[player_id]
    
    async def get_balance(self, player_id: str) -> float:
        """Get player balance"""
        wallet = await self.get_wallet(player_id)
        return wallet.balance
    
    # ===================== TRANSACTIONS =====================
    
    async def transfer_nubix(self, from_player: str, to_player: str, amount: float, 
                            reason: str = "transfer") -> Tuple[bool, Optional[NubixTransaction]]:
        """Transfer Nubix between players"""
        # Validation
        if amount < self.MIN_TRANSFER_AMOUNT or amount > self.MAX_TRANSFER_AMOUNT:
            self.logger.warning(f"Invalid transfer amount: {amount}")
            return False, None
        
        from_wallet = await self.get_wallet(from_player)
        to_wallet = await self.get_wallet(to_player)
        
        if from_wallet.balance < amount:
            self.logger.warning(f"Insufficient balance: {from_player}")
            return False, None
        
        # Execute transfer
        transaction = NubixTransaction(
            transaction_id=f"txn_{uuid.uuid4().hex[:12]}",
            from_player=from_player,
            to_player=to_player,
            amount=amount,
            transaction_type=TransactionType.PLAYER_TRANSFER,
            description=reason
        )
        
        from_wallet.balance -= amount
        from_wallet.lifetime_spent += amount
        to_wallet.balance += amount
        to_wallet.lifetime_earned += amount
        
        # Record transaction
        from_wallet.transaction_history.append(transaction)
        to_wallet.transaction_history.append(transaction)
        self.transactions.append(transaction)
        
        self.logger.info(f"Transfer: {from_player} -> {to_player}: {amount} Nubix")
        return True, transaction
    
    async def award_nubix(self, player_id: str, amount: float, reason: str = "reward") -> Optional[NubixTransaction]:
        """Award Nubix from system"""
        wallet = await self.get_wallet(player_id)
        
        transaction = NubixTransaction(
            transaction_id=f"txn_{uuid.uuid4().hex[:12]}",
            from_player=None,
            to_player=player_id,
            amount=amount,
            transaction_type=TransactionType.REWARD,
            description=reason
        )
        
        wallet.balance += amount
        wallet.lifetime_earned += amount
        wallet.transaction_history.append(transaction)
        self.transactions.append(transaction)
        self.total_circulation += amount
        
        self.logger.info(f"Reward: {player_id} +{amount} Nubix ({reason})")
        return transaction
    
    async def claim_daily_reward(self, player_id: str) -> Tuple[bool, Optional[NubixTransaction]]:
        """Claim daily login reward"""
        wallet = await self.get_wallet(player_id)
        
        if wallet.last_daily_reward:
            last_claim = datetime.fromisoformat(wallet.last_daily_reward)
            if (datetime.now() - last_claim).days < 1:
                return False, None
        
        transaction = await self.award_nubix(
            player_id,
            self.DAILY_LOGIN_REWARD,
            "daily_login"
        )
        
        wallet.last_daily_reward = datetime.now().isoformat()
        wallet.daily_earnings += self.DAILY_LOGIN_REWARD
        
        return True, transaction
    
    # ===================== ARCHIVE UPLOAD & MARKETPLACE =====================
    
    async def upload_and_list_item(self, seller_id: str, item_name: str, 
                                   price: float, category: ItemCategory,
                                   rarity: ItemRarity, file_data: bytes,
                                   file_type: str = "avatar",
                                   description: str = "") -> dict:
        """Upload file to Archive.org and create marketplace listing"""
        
        if not self.archive_uploader:
            return {"success": False, "error": "Archive uploader not configured"}
        
        # Upload to Archive
        if file_type == "avatar":
            upload_result = await self.archive_uploader.upload_avatar(
                seller_id,
                item_name,
                file_data
            )
        elif file_type == "game":
            upload_result = await self.archive_uploader.upload_game(
                seller_id,
                item_name,
                file_data
            )
        else:
            return {"success": False, "error": f"Unsupported file type: {file_type}"}
        
        if not upload_result["success"]:
            return upload_result
        
        # Create marketplace listing (PENDING_MODERATION)
        listing = MarketplaceItem(
            listing_id=f"listing_{uuid.uuid4().hex[:12]}",
            item_id=f"item_{uuid.uuid4().hex[:12]}",
            item_name=item_name,
            item_type=file_type,
            seller_id=seller_id,
            price=price,
            rarity=rarity,
            description=description or f"Custom {file_type} by {seller_id}",
            thumbnail_url=upload_result.get("archive_url", "default"),
            download_url=upload_result["download_url"],
            category=category,
            is_approved=False,  # Must be approved by moderator
            archive_identifier=upload_result["identifier"]
        )
        
        self.marketplace_listings[listing.listing_id] = listing
        
        self.logger.info(f"Item listed (pending moderation): {item_name} by {seller_id}")
        
        return {
            "success": True,
            "listing": listing,
            "archive_url": upload_result["archive_url"],
            "status": "PENDING_MODERATION"
        }
    
    async def approve_listing(self, listing_id: str) -> bool:
        """Approve listing (by moderator)"""
        if listing_id not in self.marketplace_listings:
            return False
        
        self.marketplace_listings[listing_id].is_approved = True
        self.logger.info(f"Listing approved: {listing_id}")
        return True
    
    async def reject_listing(self, listing_id: str) -> bool:
        """Reject listing (by moderator)"""
        if listing_id not in self.marketplace_listings:
            return False
        
        del self.marketplace_listings[listing_id]
        self.logger.info(f"Listing rejected and removed: {listing_id}")
        return True
    
    async def list_item(self, seller_id: str, item_name: str, price: float,
                       item_type: str, category: ItemCategory, rarity: ItemRarity,
                       description: str = "", thumbnail_url: str = "default",
                       download_url: str = "") -> MarketplaceItem:
        """List item on marketplace (for already uploaded items)"""
        listing = MarketplaceItem(
            listing_id=f"listing_{uuid.uuid4().hex[:12]}",
            item_id=f"item_{uuid.uuid4().hex[:12]}",
            item_name=item_name,
            item_type=item_type,
            seller_id=seller_id,
            price=price,
            rarity=rarity,
            description=description,
            thumbnail_url=thumbnail_url,
            download_url=download_url,
            category=category,
            is_approved=False
        )
        
        self.marketplace_listings[listing.listing_id] = listing
        self.logger.info(f"Item listed: {item_name} for {price} Nubix by {seller_id}")
        return listing
    
    async def purchase_item(self, buyer_id: str, listing_id: str, quantity: int = 1) -> Tuple[bool, Optional[MarketplaceTransaction]]:
        """Purchase item from marketplace"""
        if listing_id not in self.marketplace_listings:
            return False, None
        
        listing = self.marketplace_listings[listing_id]
        
        # Must be approved
        if not listing.is_approved:
            self.logger.warning(f"Cannot purchase unapproved listing: {listing_id}")
            return False, None
        
        # Check availability
        if listing.copies_sold + quantity > listing.copies_available:
            return False, None
        
        # Calculate prices
        total_price = listing.price * quantity
        commission = total_price * self.SKYALOX_COMMISSION_PERCENT
        seller_receives = total_price - commission
        
        # Transfer payment
        buyer_wallet = await self.get_wallet(buyer_id)
        seller_wallet = await self.get_wallet(listing.seller_id)
        
        if buyer_wallet.balance < total_price:
            return False, None
        
        # Execute transaction
        buyer_wallet.balance -= total_price
        buyer_wallet.lifetime_spent += total_price
        
        seller_wallet.balance += seller_receives
        seller_wallet.lifetime_earned += seller_receives
        
        listing.copies_sold += quantity
        
        # Record marketplace transaction
        mp_transaction = MarketplaceTransaction(
            transaction_id=f"mp_txn_{uuid.uuid4().hex[:12]}",
            buyer_id=buyer_id,
            seller_id=listing.seller_id,
            listing_id=listing_id,
            item_id=listing.item_id,
            item_name=listing.item_name,
            price=listing.price,
            quantity=quantity,
            total_price=total_price,
            commission_fee=commission,
            seller_receives=seller_receives
        )
        
        # Record economy transaction
        economy_transaction = NubixTransaction(
            transaction_id=mp_transaction.transaction_id,
            from_player=buyer_id,
            to_player=listing.seller_id,
            amount=seller_receives,
            transaction_type=TransactionType.MARKETPLACE_BUY,
            description=f"Purchase: {listing.item_name}",
            related_item_id=listing.item_id
        )
        
        self.marketplace_transactions.append(mp_transaction)
        buyer_wallet.transaction_history.append(economy_transaction)
        seller_wallet.transaction_history.append(economy_transaction)
        self.transactions.append(economy_transaction)
        
        self.logger.info(f"Purchase: {buyer_id} bought {listing.item_name}")
        return True, mp_transaction
    
    async def search_marketplace(self, category: ItemCategory = None, 
                               rarity: ItemRarity = None, max_price: float = None) -> List[MarketplaceItem]:
        """Search marketplace listings (only approved)"""
        results = []
        
        for listing in self.marketplace_listings.values():
            if not listing.is_approved:  # Only show approved items
                continue
            if category and listing.category != category:
                continue
            if rarity and listing.rarity != rarity:
                continue
            if max_price and listing.price > max_price:
                continue
            
            results.append(listing)
        
        results.sort(key=lambda x: (-x.featured, x.price))
        return results
    
    async def rate_item(self, buyer_id: str, listing_id: str, rating: int, review: str = "") -> bool:
        """Rate purchased item"""
        if listing_id not in self.marketplace_listings:
            return False
        
        listing = self.marketplace_listings[listing_id]
        listing.ratings.append((rating, review))
        
        self.logger.info(f"Rating: {listing_id} - {rating}/5 stars")
        return True
    
    # ===================== SEASON PASSES =====================
    
    async def create_season_pass(self, name: str, season_number: int, price: float,
                                premium_price: float, start_date: str, end_date: str) -> SeasonPass:
        """Create seasonal pass"""
        pass_data = SeasonPass(
            season_id=f"season_{uuid.uuid4().hex[:12]}",
            name=name,
            season_number=season_number,
            description=f"Season {season_number} - {name}",
            price=price,
            premium_price=premium_price,
            start_date=start_date,
            end_date=end_date
        )
        
        pass_data.free_rewards = [
            {"level": i+1, "reward": f"Free reward {i+1}"} 
            for i in range(20)
        ]
        
        pass_data.premium_rewards = [
            {"level": i+1, "reward": f"Premium reward {i+1}"} 
            for i in range(100)
        ]
        
        self.season_passes[pass_data.season_id] = pass_data
        
        self.logger.info(f"Season pass created: {name}")
        return pass_data
    
    async def purchase_season_pass(self, player_id: str, season_id: str, premium: bool = False) -> Tuple[bool, Optional[PlayerSeasonPass]]:
        """Purchase season pass"""
        if season_id not in self.season_passes:
            return False, None
        
        season = self.season_passes[season_id]
        wallet = await self.get_wallet(player_id)
        
        price = season.premium_price if premium else season.price
        
        if wallet.balance < price:
            return False, None
        
        wallet.balance -= price
        wallet.lifetime_spent += price
        
        player_pass = PlayerSeasonPass(
            pass_progress_id=f"pass_progress_{uuid.uuid4().hex[:12]}",
            player_id=player_id,
            season_id=season_id,
            has_premium=premium
        )
        
        self.player_season_passes[player_pass.pass_progress_id] = player_pass
        
        transaction = NubixTransaction(
            transaction_id=f"txn_{uuid.uuid4().hex[:12]}",
            from_player=player_id,
            to_player=None,
            amount=price,
            transaction_type=TransactionType.PASS_PURCHASE,
            description=f"Season {season.season_number} Pass"
        )
        
        wallet.transaction_history.append(transaction)
        self.transactions.append(transaction)
        self.total_circulation += price
        
        self.logger.info(f"Season pass purchased: {player_id}")
        return True, player_pass
    
    async def claim_pass_reward(self, pass_progress_id: str, level: int) -> Tuple[bool, Optional[float]]:
        """Claim reward from season pass"""
        if pass_progress_id not in self.player_season_passes:
            return False, None
        
        player_pass = self.player_season_passes[pass_progress_id]
        
        if level in player_pass.rewards_claimed:
            return False, None
        
        if level > player_pass.current_level:
            return False, None
        
        nubix_reward = 50.0 if player_pass.has_premium else 0.0
        
        if nubix_reward > 0:
            wallet = await self.get_wallet(player_pass.player_id)
            wallet.balance += nubix_reward
        
        player_pass.rewards_claimed.append(level)
        
        self.logger.info(f"Pass reward claimed: {player_pass.player_id} level {level}")
        return True, nubix_reward
    
    # ===================== DAILY SHOP =====================
    
    async def create_daily_shop(self, featured_item_id: str = None) -> DailyShop:
        """Create rotating daily shop"""
        shop = DailyShop(
            shop_id=f"shop_{uuid.uuid4().hex[:12]}",
            featured_item=featured_item_id
        )
        
        import random
        categories = list(ItemCategory)
        rarities = list(ItemRarity)
        
        for i in range(5):
            item = MarketplaceItem(
                listing_id=f"daily_listing_{uuid.uuid4().hex[:12]}",
                item_id=f"item_{uuid.uuid4().hex[:12]}",
                item_name=f"Daily Item {i+1}",
                item_type="cosmetic",
                seller_id="skylox_system",
                price=random.randint(50, 500),
                rarity=random.choice(rarities),
                description="Limited time daily offer",
                thumbnail_url="default",
                download_url="",
                category=random.choice(categories),
                is_approved=True
            )
            shop.listings.append(item)
        
        self.daily_shops[shop.shop_id] = shop
        
        self.logger.info(f"Daily shop created")
        return shop
    
    # ===================== ANALYTICS =====================
    
    async def get_economy_stats(self) -> dict:
        """Get economy statistics"""
        total_players = len(self.wallets)
        total_transactions = len(self.transactions)
        avg_balance = sum(w.balance for w in self.wallets.values()) / total_players if total_players > 0 else 0
        
        top_earners = sorted(
            self.wallets.values(),
            key=lambda w: w.lifetime_earned,
            reverse=True
        )[:10]
        
        approved_listings = sum(1 for l in self.marketplace_listings.values() if l.is_approved)
        pending_listings = sum(1 for l in self.marketplace_listings.values() if not l.is_approved)
        
        return {
            "total_players": total_players,
            "total_circulation": self.total_circulation,
            "total_transactions": total_transactions,
            "avg_player_balance": avg_balance,
            "marketplace_listings_approved": approved_listings,
            "marketplace_listings_pending": pending_listings,
            "completed_sales": len(self.marketplace_transactions),
            "active_passes": len([p for p in self.player_season_passes.values() if p.has_premium]),
            "top_earners": [{"player": w.player_id, "earned": w.lifetime_earned} for w in top_earners]
        }
