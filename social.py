#!/usr/bin/env python3
"""
SKYLOX SOCIAL SYSTEM
Complete social features: profiles, feed, chat, groups, clans, events, achievements
Real-time multiplayer social interaction
"""

import logging
import asyncio
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from enum import Enum

logger = logging.getLogger("SocialSystem")

# ============================================================================
# SOCIAL DATA STRUCTURES
# ============================================================================

class RelationshipType(Enum):
    FRIEND = "friend"
    BLOCKED = "blocked"
    FOLLOWING = "following"
    CLAN_MEMBER = "clan_member"

class ClanRank(Enum):
    LEADER = "leader"
    ELDER = "elder"
    MEMBER = "member"
    RECRUIT = "recruit"

class AchievementRarity(Enum):
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"

@dataclass
class SocialProfile:
    """Player social profile"""
    player_id: str
    username: str
    display_name: str
    avatar_url: str
    bio: str
    level: int = 1
    experience: int = 0
    nubix_balance: float = 1000.0
    followers: List[str] = field(default_factory=list)
    following: List[str] = field(default_factory=list)
    friends: List[str] = field(default_factory=list)
    achievements: List[str] = field(default_factory=list)
    badges: List[str] = field(default_factory=list)
    is_online: bool = True
    last_seen: str = None
    created_at: str = None
    profile_views: int = 0
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
        if self.last_seen is None:
            self.last_seen = datetime.now().isoformat()

@dataclass
class FeedPost:
    """Social feed post"""
    post_id: str
    author_id: str
    content: str
    media_urls: List[str] = field(default_factory=list)
    post_type: str = "text"  # text, image, video, link, achievement, marketplace
    likes: Dict[str, bool] = field(default_factory=dict)  # player_id -> liked
    comments: List['Comment'] = field(default_factory=list)
    shares: int = 0
    created_at: str = None
    edited_at: Optional[str] = None
    is_deleted: bool = False
    visibility: str = "public"  # public, friends, clan, private
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class Comment:
    """Comment on a feed post"""
    comment_id: str
    author_id: str
    post_id: str
    content: str
    likes: Dict[str, bool] = field(default_factory=dict)
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class ChatMessage:
    """Direct or group chat message"""
    message_id: str
    sender_id: str
    content: str
    message_type: str = "text"  # text, image, video, file, nubix_transfer
    chat_type: str = "direct"  # direct, group, clan
    recipient_id: Optional[str] = None  # For direct messages
    group_id: Optional[str] = None  # For group messages
    attachments: List[str] = field(default_factory=list)
    reactions: Dict[str, int] = field(default_factory=dict)  # emoji -> count
    is_read: bool = False
    created_at: str = None
    edited_at: Optional[str] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class Clan:
    """Player clan/guild"""
    clan_id: str
    name: str
    tag: str
    description: str
    leader_id: str
    members: Dict[str, ClanRank] = field(default_factory=dict)  # player_id -> rank
    treasury_nubix: float = 0.0
    level: int = 1
    experience: int = 0
    logo_url: str = None
    banner_url: str = None
    founded_at: str = None
    max_members: int = 100
    is_public: bool = True
    events: List['ClanEvent'] = field(default_factory=list)
    permissions: Dict[ClanRank, List[str]] = field(default_factory=dict)
    
    def __post_init__(self):
        if self.founded_at is None:
            self.founded_at = datetime.now().isoformat()
        if self.members and self.leader_id not in self.members:
            self.members[self.leader_id] = ClanRank.LEADER
        if not self.permissions:
            self.permissions = {
                ClanRank.LEADER: ["all"],
                ClanRank.ELDER: ["invite", "kick_recruit", "manage_events", "manage_treasury"],
                ClanRank.MEMBER: ["invite", "chat"],
                ClanRank.RECRUIT: ["chat"]
            }

@dataclass
class ClanEvent:
    """Clan event/mission"""
    event_id: str
    clan_id: str
    name: str
    description: str
    event_type: str  # raid, pvp, dungeon, quest, social
    start_time: str
    end_time: str
    max_participants: int
    participants: List[str] = field(default_factory=list)
    reward_nubix: float = 0.0
    status: str = "scheduled"  # scheduled, active, completed, cancelled
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class Achievement:
    """Player achievement"""
    achievement_id: str
    name: str
    description: str
    icon_url: str
    rarity: AchievementRarity
    points: int
    requirement: str
    unlock_condition: str
    reward_nubix: float = 0.0

@dataclass
class PlayerStatus:
    """Player real-time status"""
    player_id: str
    status_text: str = "Online"
    current_world: Optional[str] = None
    current_activity: str = "exploring"  # exploring, playing, building, socializing, away
    last_activity: str = None

# ============================================================================
# SOCIAL SYSTEM CORE
# ============================================================================

class SocialSystemCore:
    """Core social system engine"""
    
    def __init__(self):
        self.profiles: Dict[str, SocialProfile] = {}
        self.feed_posts: Dict[str, FeedPost] = {}
        self.chat_messages: Dict[str, ChatMessage] = {}
        self.clans: Dict[str, Clan] = {}
        self.achievements: Dict[str, Achievement] = {}
        self.player_statuses: Dict[str, PlayerStatus] = {}
        self.relationships: Dict[str, Dict[str, RelationshipType]] = {}  # from -> (to -> type)
        
        self.logger = logging.getLogger("SocialCore")
    
    # ===================== PROFILE MANAGEMENT =====================
    
    async def create_profile(self, player_id: str, username: str, avatar_url: str = "default") -> SocialProfile:
        """Create player profile"""
        profile = SocialProfile(
            player_id=player_id,
            username=username,
            display_name=username,
            avatar_url=avatar_url,
            bio=f"Welcome to {username}'s profile!"
        )
        
        self.profiles[player_id] = profile
        self.relationships[player_id] = {}
        self.player_statuses[player_id] = PlayerStatus(
            player_id=player_id,
            status_text="Welcome to Skylox!"
        )
        
        self.logger.info(f"Profile created: {username}")
        return profile
    
    async def get_profile(self, player_id: str) -> Optional[SocialProfile]:
        """Get player profile"""
        profile = self.profiles.get(player_id)
        if profile:
            profile.profile_views += 1
        return profile
    
    async def update_profile(self, player_id: str, updates: dict) -> bool:
        """Update player profile"""
        if player_id not in self.profiles:
            return False
        
        profile = self.profiles[player_id]
        
        for key, value in updates.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        
        self.logger.info(f"Profile updated: {player_id}")
        return True
    
    async def set_player_status(self, player_id: str, status: PlayerStatus):
        """Set player status"""
        self.player_statuses[player_id] = status
        self.logger.debug(f"Status updated: {player_id} -> {status.status_text}")
    
    # ===================== FEED SYSTEM =====================
    
    async def post_to_feed(self, author_id: str, content: str, media_urls: List[str] = None, 
                          post_type: str = "text", visibility: str = "public") -> FeedPost:
        """Create feed post"""
        post = FeedPost(
            post_id=f"post_{uuid.uuid4().hex[:12]}",
            author_id=author_id,
            content=content,
            media_urls=media_urls or [],
            post_type=post_type,
            visibility=visibility
        )
        
        self.feed_posts[post.post_id] = post
        self.logger.info(f"Post created by {author_id}")
        return post
    
    async def like_post(self, player_id: str, post_id: str) -> bool:
        """Like a post"""
        if post_id not in self.feed_posts:
            return False
        
        post = self.feed_posts[post_id]
        post.likes[player_id] = True
        
        self.logger.debug(f"Post liked: {post_id} by {player_id}")
        return True
    
    async def unlike_post(self, player_id: str, post_id: str) -> bool:
        """Unlike a post"""
        if post_id not in self.feed_posts:
            return False
        
        post = self.feed_posts[post_id]
        if player_id in post.likes:
            del post.likes[player_id]
        
        return True
    
    async def comment_on_post(self, author_id: str, post_id: str, content: str) -> Optional[Comment]:
        """Add comment to post"""
        if post_id not in self.feed_posts:
            return None
        
        comment = Comment(
            comment_id=f"comment_{uuid.uuid4().hex[:12]}",
            author_id=author_id,
            post_id=post_id,
            content=content
        )
        
        self.feed_posts[post_id].comments.append(comment)
        self.logger.debug(f"Comment added to {post_id}")
        return comment
    
    async def get_feed(self, player_id: str, limit: int = 50, offset: int = 0) -> List[FeedPost]:
        """Get personalized feed"""
        profile = self.profiles.get(player_id)
        if not profile:
            return []
        
        # Get posts from friends and followed players
        feed_posts = []
        
        for post_id, post in self.feed_posts.items():
            if post.is_deleted or post.visibility == "private":
                continue
            
            if post.visibility == "public":
                feed_posts.append(post)
            elif post.visibility == "friends" and post.author_id in profile.friends:
                feed_posts.append(post)
            elif post.author_id == player_id:
                feed_posts.append(post)
        
        # Sort by date
        feed_posts.sort(key=lambda x: x.created_at, reverse=True)
        
        return feed_posts[offset:offset+limit]
    
    # ===================== CHAT SYSTEM =====================
    
    async def send_chat_message(self, sender_id: str, content: str, 
                               recipient_id: str = None, group_id: str = None,
                               message_type: str = "text") -> ChatMessage:
        """Send chat message"""
        message = ChatMessage(
            message_id=f"msg_{uuid.uuid4().hex[:12]}",
            sender_id=sender_id,
            content=content,
            message_type=message_type,
            recipient_id=recipient_id,
            group_id=group_id,
            chat_type="direct" if recipient_id else "group"
        )
        
        self.chat_messages[message.message_id] = message
        self.logger.info(f"Chat message: {sender_id} -> {recipient_id or group_id}")
        return message
    
    async def get_direct_messages(self, player_a: str, player_b: str, limit: int = 50) -> List[ChatMessage]:
        """Get direct messages between two players"""
        messages = []
        
        for msg in self.chat_messages.values():
            if msg.chat_type == "direct" and (
                (msg.sender_id == player_a and msg.recipient_id == player_b) or
                (msg.sender_id == player_b and msg.recipient_id == player_a)
            ):
                messages.append(msg)
        
        messages.sort(key=lambda x: x.created_at)
        return messages[-limit:]
    
    async def add_chat_reaction(self, message_id: str, emoji: str) -> bool:
        """Add reaction to message"""
        if message_id not in self.chat_messages:
            return False
        
        message = self.chat_messages[message_id]
        message.reactions[emoji] = message.reactions.get(emoji, 0) + 1
        
        return True
    
    # ===================== RELATIONSHIP MANAGEMENT =====================
    
    async def add_friend(self, from_player: str, to_player: str) -> bool:
        """Add friend"""
        if from_player not in self.relationships:
            self.relationships[from_player] = {}
        
        self.relationships[from_player][to_player] = RelationshipType.FRIEND
        
        # Add to profiles
        if from_player in self.profiles and to_player not in self.profiles[from_player].friends:
            self.profiles[from_player].friends.append(to_player)
        
        if to_player in self.profiles and from_player not in self.profiles[to_player].friends:
            self.profiles[to_player].friends.append(from_player)
        
        self.logger.info(f"Friend added: {from_player} <-> {to_player}")
        return True
    
    async def block_player(self, from_player: str, to_player: str) -> bool:
        """Block player"""
        if from_player not in self.relationships:
            self.relationships[from_player] = {}
        
        self.relationships[from_player][to_player] = RelationshipType.BLOCKED
        self.logger.info(f"Player blocked: {from_player} -> {to_player}")
        return True
    
    async def follow_player(self, from_player: str, to_player: str) -> bool:
        """Follow player"""
        if from_player not in self.relationships:
            self.relationships[from_player] = {}
        
        self.relationships[from_player][to_player] = RelationshipType.FOLLOWING
        
        if from_player in self.profiles:
            self.profiles[from_player].following.append(to_player)
        
        if to_player in self.profiles:
            self.profiles[to_player].followers.append(from_player)
        
        self.logger.info(f"Following: {from_player} -> {to_player}")
        return True
    
    # ===================== CLAN SYSTEM =====================
    
    async def create_clan(self, leader_id: str, clan_name: str, clan_tag: str, 
                         description: str = "") -> Clan:
        """Create clan"""
        clan = Clan(
            clan_id=f"clan_{uuid.uuid4().hex[:12]}",
            name=clan_name,
            tag=clan_tag,
            description=description,
            leader_id=leader_id,
            members={leader_id: ClanRank.LEADER}
        )
        
        self.clans[clan.clan_id] = clan
        
        # Update player profile
        if leader_id in self.profiles:
            self.profiles[leader_id].badges.append(f"clan_leader_{clan.clan_id}")
        
        self.logger.info(f"Clan created: {clan_name} [{clan_tag}]")
        return clan
    
    async def join_clan(self, player_id: str, clan_id: str) -> bool:
        """Join clan"""
        if clan_id not in self.clans:
            return False
        
        clan = self.clans[clan_id]
        
        if len(clan.members) >= clan.max_members:
            self.logger.warning(f"Clan full: {clan_id}")
            return False
        
        clan.members[player_id] = ClanRank.RECRUIT
        
        self.logger.info(f"Player {player_id} joined clan {clan.name}")
        return True
    
    async def leave_clan(self, player_id: str, clan_id: str) -> bool:
        """Leave clan"""
        if clan_id not in self.clans:
            return False
        
        clan = self.clans[clan_id]
        
        if player_id not in clan.members:
            return False
        
        # Can't leave if leader (must transfer leadership)
        if clan.members[player_id] == ClanRank.LEADER:
            self.logger.warning(f"Leader cannot leave clan")
            return False
        
        del clan.members[player_id]
        self.logger.info(f"Player {player_id} left clan {clan.name}")
        return True
    
    async def promote_clan_member(self, clan_id: str, player_id: str, new_rank: ClanRank) -> bool:
        """Promote clan member"""
        if clan_id not in self.clans or player_id not in self.clans[clan_id].members:
            return False
        
        self.clans[clan_id].members[player_id] = new_rank
        self.logger.info(f"Player {player_id} promoted to {new_rank.value} in {clan_id}")
        return True
    
    async def create_clan_event(self, clan_id: str, event_name: str, event_type: str,
                               start_time: str, end_time: str, max_participants: int = 50) -> Optional[ClanEvent]:
        """Create clan event"""
        if clan_id not in self.clans:
            return None
        
        event = ClanEvent(
            event_id=f"event_{uuid.uuid4().hex[:12]}",
            clan_id=clan_id,
            name=event_name,
            description=f"{event_type} event",
            event_type=event_type,
            start_time=start_time,
            end_time=end_time,
            max_participants=max_participants
        )
        
        self.clans[clan_id].events.append(event)
        self.logger.info(f"Clan event created: {event_name}")
        return event
    
    async def get_clan_info(self, clan_id: str) -> Optional[Clan]:
        """Get clan information"""
        return self.clans.get(clan_id)
    
    # ===================== ACHIEVEMENT SYSTEM =====================
    
    async def unlock_achievement(self, player_id: str, achievement_id: str) -> bool:
        """Unlock achievement for player"""
        if player_id not in self.profiles:
            return False
        
        profile = self.profiles[player_id]
        
        if achievement_id in profile.achievements:
            return False  # Already unlocked
        
        profile.achievements.append(achievement_id)
        
        if achievement_id in self.achievements:
            achievement = self.achievements[achievement_id]
            profile.experience += achievement.points
        
        self.logger.info(f"Achievement unlocked: {player_id} -> {achievement_id}")
        return True
    
    async def register_achievement(self, name: str, description: str, rarity: AchievementRarity,
                                  points: int = 0, reward_nubix: float = 0.0) -> Achievement:
        """Register new achievement"""
        achievement = Achievement(
            achievement_id=f"ach_{uuid.uuid4().hex[:12]}",
            name=name,
            description=description,
            icon_url=f"https://archive.org/download/achievements/{name.lower().replace(' ', '_')}.png",
            rarity=rarity,
            points=points,
            requirement="Custom requirement",
            unlock_condition="Custom condition",
            reward_nubix=reward_nubix
        )
        
        self.achievements[achievement.achievement_id] = achievement
        self.logger.info(f"Achievement registered: {name}")
        return achievement
    
    # ===================== UTILITY METHODS =====================
    
    async def get_leaderboard(self, metric: str = "experience", limit: int = 100) -> List[SocialProfile]:
        """Get player leaderboard"""
        if metric == "experience":
            return sorted(
                list(self.profiles.values()),
                key=lambda p: p.experience,
                reverse=True
            )[:limit]
        elif metric == "followers":
            return sorted(
                list(self.profiles.values()),
                key=lambda p: len(p.followers),
                reverse=True
            )[:limit]
        elif metric == "level":
            return sorted(
                list(self.profiles.values()),
                key=lambda p: (p.level, p.experience),
                reverse=True
            )[:limit]
        
        return []
    
    async def get_social_stats(self) -> dict:
        """Get social system statistics"""
        return {
            "total_profiles": len(self.profiles),
            "total_posts": len(self.feed_posts),
            "total_messages": len(self.chat_messages),
            "total_clans": len(self.clans),
            "total_achievements": len(self.achievements),
            "online_players": sum(1 for p in self.profiles.values() if p.is_online),
            "total_friendships": sum(len(f) for f in self.profiles.values() for _ in f.friends) // 2
        }
