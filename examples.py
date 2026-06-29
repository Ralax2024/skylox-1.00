#!/usr/bin/env python3
"""
SKYLOX 1.00 — QUICK START GUIDE & EXAMPLES
Get started with Skylox in minutes!
"""

import asyncio
from main import SkyloxEngine
from social import ClanRank, AchievementRarity
from economy import ItemCategory, ItemRarity

# ============================================================================
# EXAMPLE 1: BASIC SETUP & PLAYER CREATION
# ============================================================================

async def example_basic_setup():
    """Example: Initialize Skylox and create a player"""
    
    print("\n" + "="*70)
    print("EXAMPLE 1: BASIC SETUP & PLAYER CREATION")
    print("="*70 + "\n")
    
    # Initialize engine
    engine = SkyloxEngine()
    await engine.initialize()
    
    # Create player
    player_profile = await engine.create_new_player("HeroPlayer")
    
    print(f"✅ Player created!")
    print(f"   ID: {player_profile.player_id}")
    print(f"   Username: {player_profile.username}")
    print(f"   Balance: {player_profile.nubix_balance} Nubix")
    
    return engine

# ============================================================================
# EXAMPLE 2: SOCIAL SYSTEM USAGE
# ============================================================================

async def example_social_system(engine):
    """Example: Use social features"""
    
    print("\n" + "="*70)
    print("EXAMPLE 2: SOCIAL SYSTEM")
    print("="*70 + "\n")
    
    social = engine.social_system
    
    # Create second player for interaction
    player2 = await social.create_profile("player_002", "FriendPlayer", "default")
    
    # Post to feed
    post = await social.post_to_feed(
        engine.current_player.player_id,
        "🎮 Just started playing Skylox! This is amazing!",
        post_type="text",
        visibility="public"
    )
    
    print(f"✅ Posted to feed:")
    print(f"   Post ID: {post.post_id}")
    print(f"   Content: {post.content}")
    
    # Like the post
    await social.like_post("player_002", post.post_id)
    print(f"✅ Player 2 liked your post! Likes: {len(post.likes)}")
    
    # Add comment
    comment = await social.comment_on_post(
        "player_002",
        post.post_id,
        "Awesome! Let's play together! 🎉"
    )
    print(f"✅ Comment added: {comment.content}")
    
    # Add friend
    await social.add_friend(engine.current_player.player_id, "player_002")
    print(f"✅ Added friend! Friends: {len(engine.current_player.friends)}")
    
    # Create clan
    clan = await social.create_clan(
        engine.current_player.player_id,
        "Dragon Slayers",
        "DS",
        "An elite clan for dragon hunting"
    )
    
    print(f"✅ Clan created!")
    print(f"   Name: {clan.name}")
    print(f"   Tag: {clan.tag}")
    print(f"   Members: {len(clan.members)}")
    
    # Join clan with second player
    await social.join_clan("player_002", clan.clan_id)
    print(f"✅ Player 2 joined clan! Members: {len(clan.members)}")

# ============================================================================
# EXAMPLE 3: ECONOMY & MARKETPLACE
# ============================================================================

async def example_economy(engine):
    """Example: Use Nubix economy"""
    
    print("\n" + "="*70)
    print("EXAMPLE 3: NUBIX ECONOMY & MARKETPLACE")
    print("="*70 + "\n")
    
    economy = engine.economy
    player_id = engine.current_player.player_id
    
    # Check balance
    balance = await economy.get_balance(player_id)
    print(f"✅ Current balance: {balance} Nubix")
    
    # Transfer Nubix to another player
    success, txn = await economy.transfer_nubix(
        player_id,
        "player_002",
        100.0,
        "Gift for playing together"
    )
    
    if success:
        print(f"✅ Transferred 100 Nubix to player_002")
        print(f"   New balance: {await economy.get_balance(player_id)} Nubix")
    
    # Claim daily reward
    success, reward_txn = await economy.claim_daily_reward(player_id)
    if success:
        print(f"✅ Daily reward claimed! +{economy.DAILY_LOGIN_REWARD} Nubix")
    
    # List item on marketplace
    item = await economy.list_item(
        seller_id=player_id,
        item_name="Legendary Dragon Sword",
        price=500.0,
        item_type="weapon",
        category=ItemCategory.WEAPON,
        rarity=ItemRarity.LEGENDARY,
        description="Forged in the fires of Mount Inferno",
        download_url="https://archive.org/download/weapons/dragon_sword.glb"
    )
    
    print(f"✅ Item listed on marketplace!")
    print(f"   Item: {item.item_name}")
    print(f"   Price: {item.price} Nubix")
    print(f"   Rarity: {item.rarity.value}")
    
    # Search marketplace
    results = await economy.search_marketplace(
        category=ItemCategory.WEAPON,
        rarity=ItemRarity.LEGENDARY
    )
    print(f"✅ Found {len(results)} legendary weapons")
    
    # Purchase item with another player
    success, purchase = await economy.purchase_item(
        buyer_id="player_002",
        listing_id=item.listing_id
    )
    
    if success:
        print(f"✅ Item purchased!")
        print(f"   Seller received: {purchase.seller_receives} Nubix")
        print(f"   Skylox commission: {purchase.commission_fee} Nubix")
    
    # Create season pass
    season = await economy.create_season_pass(
        name="Dragon Age",
        season_number=1,
        price=900.0,
        premium_price=1200.0,
        start_date="2025-01-15",
        end_date="2025-03-31"
    )
    
    print(f"✅ Season pass created!")
    print(f"   Name: {season.name}")
    print(f"   Levels: {season.max_level}")
    print(f"   Premium price: {season.premium_price} Nubix")

# ============================================================================
# EXAMPLE 4: MULTIPLAYER & WORLDS
# ============================================================================

async def example_multiplayer(engine):
    """Example: Multiplayer world interaction"""
    
    print("\n" + "="*70)
    print("EXAMPLE 4: MULTIPLAYER WORLDS")
    print("="*70 + "\n")
    
    player_id = engine.current_player.player_id
    world_manager = engine.world_manager
    social = engine.social_system
    
    # Join world
    success = await engine.join_world("world_main")
    if success:
        print(f"✅ Joined world: {engine.current_world.name}")
        print(f"   Max players: {engine.current_world.max_players}")
        print(f"   Current players: {engine.current_world.current_players}")
    
    # Spawn another player in same world
    await world_manager.spawn_player("player_002", "world_main", position=(10, 0, 10))
    print(f"✅ Another player spawned in world")
    
    # Simulate player movement
    print(f"✅ Simulating player movement...")
    
    movements = ["forward", "right", "forward", "left"]
    for i, direction in enumerate(movements):
        await engine.handle_player_movement(direction)
        print(f"   Move {i+1}: {direction}")
    
    # Get nearby players
    nearby = await world_manager.get_nearby_players(player_id, range_meters=100)
    print(f"✅ Nearby players: {len(nearby)}")
    for nearby_player in nearby:
        print(f"   - {nearby_player['player_id']} ({nearby_player['distance']:.2f}m)")
    
    # Send chat message
    await social.send_chat_message(
        sender_id=player_id,
        to_player="player_002",
        message="Hey, let's team up! 🎮"
    )
    print(f"✅ Chat message sent")
    
    # Get direct messages
    messages = await social.get_direct_messages(player_id, "player_002")
    print(f"✅ Chat history: {len(messages)} messages")

# ============================================================================
# EXAMPLE 5: P2P NETWORK
# ============================================================================

async def example_p2p_network(engine):
    """Example: P2P network operation"""
    
    print("\n" + "="*70)
    print("EXAMPLE 5: P2P NETWORK")
    print("="*70 + "\n")
    
    network = engine.p2p_network
    
    # Check network status
    status = await network.get_status()
    print(f"✅ Network status:")
    print(f"   Local node: {status['local_node'][:16]}...")
    print(f"   Running: {status['is_running']}")
    print(f"   Connected peers: {status['health']['connected_peers']}")
    print(f"   Cloud fallback: {status['cloud_fallback_active']}")
    
    # Get network health
    health = await network.local_node.get_network_health()
    print(f"✅ Network health:")
    print(f"   Node type: {health['is_running']}")
    print(f"   Relay enabled: {health['relay_enabled']}")

# ============================================================================
# EXAMPLE 6: ACHIEVEMENTS
# ============================================================================

async def example_achievements(engine):
    """Example: Achievement system"""
    
    print("\n" + "="*70)
    print("EXAMPLE 6: ACHIEVEMENTS")
    print("="*70 + "\n")
    
    social = engine.social_system
    player_id = engine.current_player.player_id
    
    # Register achievements
    ach1 = await social.register_achievement(
        name="First Steps",
        description="Complete your first game",
        rarity=AchievementRarity.COMMON,
        points=10,
        reward_nubix=50.0
    )
    
    ach2 = await social.register_achievement(
        name="Dragon Slayer",
        description="Defeat a dragon",
        rarity=AchievementRarity.EPIC,
        points=100,
        reward_nubix=500.0
    )
    
    print(f"✅ Achievements registered!")
    
    # Unlock achievement
    await social.unlock_achievement(player_id, ach1.achievement_id)
    print(f"✅ Achievement unlocked: {ach1.name}")
    
    # Get achievements
    profile = await social.get_profile(player_id)
    print(f"✅ Player achievements: {len(profile.achievements)}")

# ============================================================================
# EXAMPLE 7: SYSTEM STATISTICS
# ============================================================================

async def example_statistics(engine):
    """Example: Get system statistics"""
    
    print("\n" + "="*70)
    print("EXAMPLE 7: SYSTEM STATISTICS")
    print("="*70 + "\n")
    
    # Social stats
    social_stats = await engine.social_system.get_social_stats()
    print(f"✅ Social Statistics:")
    print(f"   Total profiles: {social_stats['total_profiles']}")
    print(f"   Total posts: {social_stats['total_posts']}")
    print(f"   Total messages: {social_stats['total_messages']}")
    print(f"   Total clans: {social_stats['total_clans']}")
    print(f"   Online players: {social_stats['online_players']}")
    
    # Economy stats
    economy_stats = await engine.economy.get_economy_stats()
    print(f"\n✅ Economy Statistics:")
    print(f"   Total players: {economy_stats['total_players']}")
    print(f"   Nubix circulation: {economy_stats['total_circulation']:.2f}")
    print(f"   Average balance: {economy_stats['avg_player_balance']:.2f}")
    print(f"   Marketplace listings: {economy_stats['marketplace_listings']}")
    print(f"   Completed sales: {economy_stats['completed_sales']}")

# ============================================================================
# MAIN DEMO
# ============================================================================

async def main():
    """Run all examples"""
    
    print("""
    ╔══════════════════════════════════════════════════════════════════════════╗
    ║                                                                          ║
    ║        🚀 SKYLOX 1.00 — QUICK START EXAMPLES 🚀                         ║
    ║                                                                          ║
    ║  Demonstrating all major systems and features                           ║
    ║                                                                          ║
    ╚══════════════════════════════════════════════════════════════════════════╝
    """)
    
    try:
        # Example 1: Basic setup
        engine = await example_basic_setup()
        
        # Example 2: Social system
        await example_social_system(engine)
        
        # Example 3: Economy
        await example_economy(engine)
        
        # Example 4: Multiplayer
        await example_multiplayer(engine)
        
        # Example 5: P2P Network
        await example_p2p_network(engine)
        
        # Example 6: Achievements
        await example_achievements(engine)
        
        # Example 7: Statistics
        await example_statistics(engine)
        
        # Shutdown
        print("\n" + "="*70)
        print("SHUTTING DOWN")
        print("="*70 + "\n")
        
        await engine.shutdown()
        
        print("✅ All examples completed successfully!")
        
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
