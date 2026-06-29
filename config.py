#!/usr/bin/env python3
"""
SKYLOX 1.00 — CONFIGURATION FILE
Global configuration for all systems
"""

import os
from datetime import datetime, timedelta

# ============================================================================
# GAME ENGINE CONFIG
# ============================================================================

GAME_CONFIG = {
    "name": "Skylox 1.00",
    "version": "1.0.0",
    "release_date": "2025-01-15",
    "developer": "Skylox Development Team",
    "license": "MIT + Community Governance",
    "fps": 60,
    "max_frame_time": 0.016667,  # 60 FPS
    "debug_mode": True,
    "auto_save_interval": 300,  # 5 minutes
    "max_players_per_world": 1000,
    "chunk_size": 16,
    "render_distance": 128,
}

# ============================================================================
# P2P NETWORK CONFIG
# ============================================================================

P2P_CONFIG = {
    "enabled": True,
    "default_port": 9999,
    "max_connections": 1000,
    "max_relays": 50,
    "heartbeat_interval": 5,  # seconds
    "connection_timeout": 30,  # seconds
    "message_timeout": 10,  # seconds
    "stun_servers": [
        "stun.l.google.com:19302",
        "stun1.l.google.com:19302",
        "stun2.l.google.com:19302",
    ],
    "bootstrap_peers": [
        {"address": "bootstrap1.skylox.io:9999", "type": "relay"},
        {"address": "bootstrap2.skylox.io:9999", "type": "relay"},
    ],
    "nat_traversal": {
        "enabled": True,
        "hole_punch_timeout": 5,
        "upnp_enabled": True,
    },
    "bandwidth_limit_mbps": 1000,
    "cloud_fallback": {
        "enabled": True,
        "auto_activate": True,
        "threshold_disconnected_peers": 0.5,  # 50% disconnected
        "servers": [
            {"id": "cloud_us_east", "region": "US-East", "address": "cloud1.skylox.io:443"},
            {"id": "cloud_eu_west", "region": "EU-West", "address": "cloud2.skylox.io:443"},
            {"id": "cloud_asia_se", "region": "Asia-SE", "address": "cloud3.skylox.io:443"},
        ]
    }
}

# ============================================================================
# SOCIAL SYSTEM CONFIG
# ============================================================================

SOCIAL_CONFIG = {
    "enabled": True,
    "default_avatar": "https://archive.org/download/avatars/default.glb",
    "max_friends": 1000,
    "max_clan_members": 500,
    "max_chat_history": 10000,
    "feed_retention_days": 90,
    "message_retention_days": 180,
    "achievements": {
        "enabled": True,
        "auto_unlock": True,
    },
    "profile_views_tracking": True,
    "follower_notifications": True,
    "clan_events": {
        "max_per_clan": 50,
        "max_participants": 100,
    },
    "moderation": {
        "enabled": True,
        "content_filter": True,
        "spam_detection": True,
        "max_posts_per_day": 100,
    }
}

# ============================================================================
# NUBIX ECONOMY CONFIG
# ============================================================================

ECONOMY_CONFIG = {
    "enabled": True,
    "currency_name": "Nubix",
    "currency_symbol": "⊙",
    "starting_balance": 1000.0,
    "max_transaction_amount": 100000.0,
    "min_transaction_amount": 1.0,
    "daily_reward": {
        "amount": 100.0,
        "enabled": True,
        "claim_window_hours": 24,
    },
    "marketplace": {
        "enabled": True,
        "commission_percent": 0.10,  # 10% to Skylox
        "item_list_fee": 0.0,
        "max_listings_per_player": 100,
        "listing_duration_days": 30,
        "auto_remove_expired": True,
        "featured_slot_cost": 50.0,
    },
    "season_passes": {
        "enabled": True,
        "max_levels": 100,
        "level_xp_requirement": 1000,
        "seasons": [
            {
                "season_number": 1,
                "name": "Dragon Age",
                "start_date": "2025-01-15",
                "end_date": "2025-03-31",
                "free_price": 0.0,
                "premium_price": 1200.0,
            },
            {
                "season_number": 2,
                "name": "Mystic Realms",
                "start_date": "2025-04-01",
                "end_date": "2025-06-30",
                "free_price": 0.0,
                "premium_price": 1200.0,
            },
        ]
    },
    "daily_shop": {
        "enabled": True,
        "rotation_hour": 0,  # Rotate at midnight UTC
        "max_items": 10,
        "featured_items": 3,
    },
    "rich_player_tax": {
        "enabled": False,  # Disabled by default
        "threshold": 1000000.0,
        "tax_rate": 0.05,
    }
}

# ============================================================================
# WORLD CONFIG
# ============================================================================

WORLD_CONFIG = {
    "default_worlds": [
        {
            "world_id": "world_main",
            "name": "Prime World",
            "description": "Main exploration world",
            "max_players": 1000,
            "spawn_point": (0, 0, 0),
            "weather_enabled": True,
            "time_cycle_enabled": True,
            "pvp_enabled": False,
            "persistent": True,
        },
        {
            "world_id": "world_social",
            "name": "Social Hub",
            "description": "Central social gathering area",
            "max_players": 500,
            "spawn_point": (0, 0, 0),
            "weather_enabled": False,
            "time_cycle_enabled": False,
            "pvp_enabled": False,
            "persistent": True,
        },
    ],
    "terrain": {
        "generation_seed": 42,
        "height_scale": 256,
        "biome_size": 64,
        "generate_features": True,
    },
    "entity_limits": {
        "max_entities_per_world": 10000,
        "max_entities_per_player": 100,
        "max_dynamic_objects": 5000,
    },
    "simulation": {
        "physics_enabled": True,
        "weather_enabled": True,
        "day_night_cycle_enabled": True,
        "animal_ai_enabled": True,
        "npc_ai_enabled": True,
    }
}

# ============================================================================
# ARCHIVE.ORG API CONFIG
# ============================================================================

ARCHIVE_CONFIG = {
    "enabled": True,
    "base_url": "https://archive.org/download",
    "api_endpoint": "https://archive.org/advancedsearch.php",
    "cache_enabled": True,
    "cache_size_mb": 500,
    "cache_expiry_hours": 24,
    "supported_formats": {
        "avatars": [".glb", ".fbx", ".obj"],
        "games": [".zip", ".exe", ".rar"],
        "videos": [".mp4", ".webm", ".mkv"],
        "models": [".glb", ".obj", ".fbx"],
        "audio": [".mp3", ".wav", ".flac"],
        "images": [".png", ".jpg", ".webp"],
    },
    "max_file_size_mb": 2000,
    "timeout_seconds": 30,
    "retry_attempts": 3,
}

# ============================================================================
# PLUGIN SYSTEM CONFIG
# ============================================================================

PLUGIN_CONFIG = {
    "enabled": True,
    "plugin_directory": "./plugins",
    "auto_load": True,
    "sandbox_enabled": True,
    "max_plugins": 100,
    "permissions": {
        "network": ["send_message", "receive_message", "relay"],
        "filesystem": ["read", "write"],
        "graphics": ["render", "load_assets"],
        "social": ["post", "message", "clan"],
        "economy": ["transfer", "purchase"],
        "admin": ["kick_player", "ban_player", "shutdown"],
    },
    "allowed_extensions": [".skyplugin", ".py", ".lua"],
    "auto_update": True,
    "update_check_interval_hours": 24,
}

# ============================================================================
# SECURITY CONFIG
# ============================================================================

SECURITY_CONFIG = {
    "encryption_enabled": True,
    "tls_enabled": True,
    "ssl_version": "TLSv1.3",
    "certificate_verification": True,
    "message_signing": True,
    "rate_limiting": {
        "enabled": True,
        "requests_per_second": 100,
        "ban_duration_minutes": 15,
    },
    "input_validation": {
        "enabled": True,
        "max_string_length": 1000,
        "max_message_size_kb": 1,
    },
    "ddos_protection": {
        "enabled": True,
        "threshold_packets_per_second": 1000,
        "blacklist_duration_minutes": 60,
    },
    "password_hashing": {
        "algorithm": "argon2",
        "iterations": 2,
        "parallelism": 8,
    },
    "api_keys": {
        "required": True,
        "rotation_days": 90,
    }
}

# ============================================================================
# DATABASE CONFIG
# ============================================================================

DATABASE_CONFIG = {
    "type": "sqlite",  # or "postgresql", "mongodb"
    "sqlite": {
        "path": "./skylox.db",
        "auto_backup": True,
        "backup_interval_hours": 1,
    },
    "postgresql": {
        "host": "localhost",
        "port": 5432,
        "database": "skylox",
        "user": "skylox_user",
        "password": os.getenv("DB_PASSWORD", ""),
    },
    "mongodb": {
        "uri": os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
        "database": "skylox",
    },
    "connection_pool": {
        "min_size": 5,
        "max_size": 20,
        "timeout": 10,
    },
    "backup": {
        "enabled": True,
        "interval_hours": 6,
        "retention_days": 30,
        "destination": "./backups",
    }
}

# ============================================================================
# LOGGING CONFIG
# ============================================================================

LOGGING_CONFIG = {
    "level": "INFO",  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    "format": "[%(asctime)s] %(name)s - %(levelname)s: %(message)s",
    "file_logging": {
        "enabled": True,
        "directory": "./logs",
        "max_size_mb": 100,
        "backup_count": 10,
    },
    "console_logging": {
        "enabled": True,
        "colors": True,
    },
    "performance_logging": {
        "enabled": True,
        "fps_logging": True,
        "memory_logging": True,
        "network_logging": True,
    }
}

# ============================================================================
# PERFORMANCE CONFIG
# ============================================================================

PERFORMANCE_CONFIG = {
    "max_threads": 16,
    "chunk_processing_interval": 0.1,
    "entity_update_distance": 256,
    "lod_enabled": True,
    "lod_distances": {
        "ultra_detail": 32,
        "high_detail": 64,
        "medium_detail": 128,
        "low_detail": 256,
        "culled": 512,
    },
    "memory": {
        "soft_limit_mb": 2048,
        "hard_limit_mb": 4096,
        "gc_threshold_percent": 80,
    },
    "network": {
        "message_batching": True,
        "batch_size": 32,
        "compression": True,
        "compression_level": 6,
    }
}

# ============================================================================
# FEATURE FLAGS
# ============================================================================

FEATURE_FLAGS = {
    "p2p_network": True,
    "social_system": True,
    "nubix_economy": True,
    "marketplace": True,
    "season_passes": True,
    "clans": True,
    "achievements": True,
    "plugins": True,
    "archive_api": True,
    "crossplay": True,
    "crosssave": True,
    "mod_support": True,
    "custom_servers": True,
    "replay_system": False,  # Coming soon
    "vr_support": False,  # Coming soon
    "voice_chat": False,  # Coming soon
}

# ============================================================================
# METADATA
# ============================================================================

METADATA = {
    "build_number": 1,
    "build_date": datetime.now().isoformat(),
    "commit_hash": "abc123def456",
    "branch": "main",
    "environment": "development",  # development, staging, production
}

# ============================================================================
# DEFAULTS
# ============================================================================

DEFAULTS = {
    "language": "en",
    "region": "US",
    "timezone": "UTC",
    "date_format": "%Y-%m-%d",
    "time_format": "%H:%M:%S",
}
