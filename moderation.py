#!/usr/bin/env python3
"""
SKYLOX MODERATION SYSTEM v1.0
Complete moderation system for player uploads
Approves/rejects marketplace items before they become public
"""

import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum

logger = logging.getLogger("ModerationSystem")

# ============================================================================
# MODERATION DATA STRUCTURES
# ============================================================================

class UploadStatus(Enum):
    PENDING = "pending"              # Waiting for review
    APPROVED = "approved"            # Approved, public
    REJECTED = "rejected"            # Rejected, hidden
    FLAGGED = "flagged"             # Suspected violation
    APPEAL = "appeal"               # Creator appealed rejection

class ModerationReason(Enum):
    INAPPROPRIATE_CONTENT = "inappropriate_content"
    COPYRIGHT_VIOLATION = "copyright_violation"
    SPAM = "spam"
    LOW_QUALITY = "low_quality"
    MALWARE_SUSPECTED = "malware_suspected"
    OTHER = "other"

@dataclass
class UploadReview:
    """Review of an upload"""
    review_id: str
    upload_id: str
    uploader_id: str
    item_name: str
    item_type: str  # avatar, game, etc
    archive_url: str
    status: UploadStatus
    reviewer_id: Optional[str] = None
    reason: ModerationReason = ModerationReason.OTHER
    notes: str = ""
    created_at: str = None
    reviewed_at: Optional[str] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class AppealReview:
    """Appeal of a rejected item"""
    appeal_id: str
    upload_id: str
    uploader_id: str
    original_review_id: str
    appeal_message: str
    appeal_status: UploadStatus = UploadStatus.APPEAL
    appeal_reviewer_id: Optional[str] = None
    appeal_notes: str = ""
    created_at: str = None
    reviewed_at: Optional[str] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class ModerationStats:
    """Statistics about moderation"""
    total_uploads: int = 0
    total_reviews: int = 0
    total_approved: int = 0
    total_rejected: int = 0
    total_flagged: int = 0
    total_appeals: int = 0
    approval_rate: float = 0.0
    average_review_time_minutes: float = 0.0
    most_common_rejection_reason: Optional[str] = None

# ============================================================================
# MODERATION SYSTEM CORE
# ============================================================================

class ModerationSystem:
    """Complete moderation system for marketplace uploads"""
    
    def __init__(self, admin_id: str = "Ralax2024"):
        self.uploads: Dict[str, dict] = {}
        self.reviews: Dict[str, UploadReview] = {}
        self.appeals: Dict[str, AppealReview] = {}
        self.moderators: List[str] = [admin_id]  # Main admin
        self.pending_queue: List[str] = []
        self.flagged_queue: List[str] = []
        self.appeal_queue: List[str] = []
        self.logger = logging.getLogger("Moderation")
    
    # ===================== MODERATOR MANAGEMENT =====================
    
    async def add_moderator(self, admin_id: str, new_moderator_id: str) -> bool:
        """Add new moderator (admin only)"""
        if admin_id not in self.moderators or admin_id != "Ralax2024":
            return False
        
        if new_moderator_id not in self.moderators:
            self.moderators.append(new_moderator_id)
            self.logger.info(f"Moderator added: {new_moderator_id}")
            return True
        
        return False
    
    async def remove_moderator(self, admin_id: str, moderator_id: str) -> bool:
        """Remove moderator (admin only)"""
        if admin_id not in ["Ralax2024"]:
            return False
        
        if moderator_id in self.moderators and moderator_id != "Ralax2024":
            self.moderators.remove(moderator_id)
            self.logger.info(f"Moderator removed: {moderator_id}")
            return True
        
        return False
    
    # ===================== UPLOAD SUBMISSION =====================
    
    async def submit_upload(self, player_id: str, item_name: str, 
                           archive_url: str, archive_identifier: str,
                           file_type: str, listing_id: str) -> str:
        """Player submits upload for moderation"""
        
        upload_id = f"upload_{uuid.uuid4().hex[:12]}"
        
        upload = {
            "upload_id": upload_id,
            "player_id": player_id,
            "item_name": item_name,
            "file_type": file_type,  # avatar, game, video
            "archive_url": archive_url,
            "archive_identifier": archive_identifier,
            "listing_id": listing_id,
            "submitted_at": datetime.now().isoformat(),
            "status": UploadStatus.PENDING,
            "views": 0,
            "downloads": 0,
            "flags_count": 0,
        }
        
        self.uploads[upload_id] = upload
        self.pending_queue.append(upload_id)
        
        self.logger.info(f"Upload submitted: {player_id} - {item_name} ({upload_id})")
        return upload_id
    
    # ===================== QUEUE MANAGEMENT =====================
    
    async def get_pending_uploads(self, limit: int = 20) -> List[dict]:
        """Get uploads waiting for review"""
        
        pending = [
            self.uploads[uid] for uid in self.pending_queue[:limit]
            if uid in self.uploads
        ]
        
        return sorted(pending, key=lambda x: x["submitted_at"])
    
    async def get_flagged_uploads(self, limit: int = 20) -> List[dict]:
        """Get flagged uploads"""
        
        flagged = [
            self.uploads[uid] for uid in self.flagged_queue[:limit]
            if uid in self.uploads
        ]
        
        return flagged
    
    async def get_appeal_queue(self, limit: int = 20) -> List[dict]:
        """Get appeals waiting for review"""
        
        appeal_data = []
        for appeal_id in self.appeal_queue[:limit]:
            if appeal_id in self.appeals:
                appeal = self.appeals[appeal_id]
                appeal_data.append({
                    "appeal_id": appeal_id,
                    "upload_id": appeal.upload_id,
                    "uploader": appeal.uploader_id,
                    "message": appeal.appeal_message,
                    "created_at": appeal.created_at
                })
        
        return appeal_data
    
    # ===================== REVIEW & APPROVAL =====================
    
    async def approve_upload(self, upload_id: str, moderator_id: str, 
                            notes: str = "") -> dict:
        """Approve an upload (make it public)"""
        
        if moderator_id not in self.moderators:
            return {"success": False, "error": "Not a moderator"}
        
        if upload_id not in self.uploads:
            return {"success": False, "error": "Upload not found"}
        
        upload = self.uploads[upload_id]
        
        # Change status
        upload["status"] = UploadStatus.APPROVED
        upload["reviewed_at"] = datetime.now().isoformat()
        
        # Create review record
        review = UploadReview(
            review_id=f"review_{uuid.uuid4().hex[:12]}",
            upload_id=upload_id,
            uploader_id=upload["player_id"],
            item_name=upload["item_name"],
            item_type=upload["file_type"],
            archive_url=upload["archive_url"],
            status=UploadStatus.APPROVED,
            reviewer_id=moderator_id,
            notes=notes
        )
        review.reviewed_at = datetime.now().isoformat()
        
        self.reviews[review.review_id] = review
        
        # Remove from pending queue
        if upload_id in self.pending_queue:
            self.pending_queue.remove(upload_id)
        
        self.logger.info(f"✅ Upload APPROVED: {upload_id}")
        
        return {
            "success": True,
            "upload": upload,
            "review_id": review.review_id,
            "message": f"Upload '{upload['item_name']}' has been approved!"
        }
    
    async def reject_upload(self, upload_id: str, moderator_id: str,
                           reason: ModerationReason, notes: str = "") -> dict:
        """Reject an upload (hide it)"""
        
        if moderator_id not in self.moderators:
            return {"success": False, "error": "Not a moderator"}
        
        if upload_id not in self.uploads:
            return {"success": False, "error": "Upload not found"}
        
        upload = self.uploads[upload_id]
        
        # Change status
        upload["status"] = UploadStatus.REJECTED
        upload["reviewed_at"] = datetime.now().isoformat()
        upload["rejection_reason"] = reason.value
        
        # Create review record
        review = UploadReview(
            review_id=f"review_{uuid.uuid4().hex[:12]}",
            upload_id=upload_id,
            uploader_id=upload["player_id"],
            item_name=upload["item_name"],
            item_type=upload["file_type"],
            archive_url=upload["archive_url"],
            status=UploadStatus.REJECTED,
            reviewer_id=moderator_id,
            reason=reason,
            notes=notes
        )
        review.reviewed_at = datetime.now().isoformat()
        
        self.reviews[review.review_id] = review
        
        # Remove from pending queue
        if upload_id in self.pending_queue:
            self.pending_queue.remove(upload_id)
        
        self.logger.info(f"❌ Upload REJECTED: {upload_id} - Reason: {reason.value}")
        
        return {
            "success": True,
            "reason": reason.value,
            "notes": notes,
            "message": f"Upload '{upload['item_name']}' has been rejected. Creator can appeal."
        }
    
    # ===================== FLAGGING SYSTEM =====================
    
    async def flag_upload(self, upload_id: str, reason: ModerationReason, 
                         reporter_id: str = "system") -> dict:
        """Flag an upload as suspicious"""
        
        if upload_id not in self.uploads:
            return {"success": False, "error": "Upload not found"}
        
        upload = self.uploads[upload_id]
        upload["flags_count"] = upload.get("flags_count", 0) + 1
        
        # Auto-flag if too many reports
        if upload["flags_count"] >= 3 and upload["status"] != UploadStatus.FLAGGED:
            upload["status"] = UploadStatus.FLAGGED
            if upload_id not in self.flagged_queue:
                self.flagged_queue.append(upload_id)
        
        upload["flag_reason"] = reason.value
        upload["flagged_at"] = datetime.now().isoformat()
        
        self.logger.warning(f"⚠️  Upload FLAGGED: {upload_id} - {reason.value} (count: {upload['flags_count']})")
        
        return {"success": True, "flags_count": upload["flags_count"]}
    
    # ===================== APPEALS SYSTEM =====================
    
    async def submit_appeal(self, upload_id: str, uploader_id: str, 
                           appeal_message: str) -> dict:
        """Creator appeals a rejection"""
        
        if upload_id not in self.uploads:
            return {"success": False, "error": "Upload not found"}
        
        upload = self.uploads[upload_id]
        
        if upload["status"] != UploadStatus.REJECTED:
            return {"success": False, "error": "Can only appeal rejected uploads"}
        
        # Find original review
        original_review_id = None
        for review_id, review in self.reviews.items():
            if review.upload_id == upload_id:
                original_review_id = review_id
                break
        
        if not original_review_id:
            return {"success": False, "error": "Original review not found"}
        
        # Create appeal
        appeal = AppealReview(
            appeal_id=f"appeal_{uuid.uuid4().hex[:12]}",
            upload_id=upload_id,
            uploader_id=uploader_id,
            original_review_id=original_review_id,
            appeal_message=appeal_message,
            appeal_status=UploadStatus.APPEAL
        )
        
        self.appeals[appeal.appeal_id] = appeal
        self.appeal_queue.append(appeal.appeal_id)
        
        upload["status"] = UploadStatus.APPEAL
        upload["appeal_id"] = appeal.appeal_id
        
        self.logger.info(f"🔄 Appeal submitted: {appeal.appeal_id} for {upload_id}")
        
        return {
            "success": True,
            "appeal_id": appeal.appeal_id,
            "message": "Your appeal has been submitted for review"
        }
    
    async def review_appeal(self, appeal_id: str, moderator_id: str,
                           approved: bool, notes: str = "") -> dict:
        """Review an appeal"""
        
        if moderator_id not in self.moderators:
            return {"success": False, "error": "Not a moderator"}
        
        if appeal_id not in self.appeals:
            return {"success": False, "error": "Appeal not found"}
        
        appeal = self.appeals[appeal_id]
        
        # Handle approval
        if approved:
            appeal.appeal_status = UploadStatus.APPROVED
            self.uploads[appeal.upload_id]["status"] = UploadStatus.APPROVED
            result = "APPROVED"
        else:
            appeal.appeal_status = UploadStatus.REJECTED
            result = "REJECTED"
        
        appeal.appeal_reviewer_id = moderator_id
        appeal.appeal_notes = notes
        appeal.reviewed_at = datetime.now().isoformat()
        
        # Remove from queue
        if appeal_id in self.appeal_queue:
            self.appeal_queue.remove(appeal_id)
        
        self.logger.info(f"Appeal {result}: {appeal_id}")
        
        return {
            "success": True,
            "result": result,
            "message": f"Appeal has been {result.lower()}"
        }
    
    # ===================== STATISTICS =====================
    
    async def get_moderation_stats(self) -> ModerationStats:
        """Get moderation statistics"""
        
        total = len(self.uploads)
        total_reviews = len(self.reviews)
        approved = sum(1 for u in self.uploads.values() if u["status"] == UploadStatus.APPROVED)
        rejected = sum(1 for u in self.uploads.values() if u["status"] == UploadStatus.REJECTED)
        flagged = sum(1 for u in self.uploads.values() if u["status"] == UploadStatus.FLAGGED)
        appeals = len(self.appeals)
        
        approval_rate = approved / total if total > 0 else 0.0
        
        # Calculate average review time
        review_times = []
        for review in self.reviews.values():
            if review.reviewed_at and review.created_at:
                submitted = datetime.fromisoformat(review.created_at)
                reviewed = datetime.fromisoformat(review.reviewed_at)
                review_times.append((reviewed - submitted).total_seconds() / 60)
        
        avg_review_time = sum(review_times) / len(review_times) if review_times else 0
        
        # Most common rejection reason
        rejection_reasons = {}
        for review in self.reviews.values():
            if review.status == UploadStatus.REJECTED:
                reason = review.reason.value
                rejection_reasons[reason] = rejection_reasons.get(reason, 0) + 1
        
        most_common_reason = max(rejection_reasons, key=rejection_reasons.get) if rejection_reasons else None
        
        return ModerationStats(
            total_uploads=total,
            total_reviews=total_reviews,
            total_approved=approved,
            total_rejected=rejected,
            total_flagged=flagged,
            total_appeals=appeals,
            approval_rate=approval_rate,
            average_review_time_minutes=avg_review_time,
            most_common_rejection_reason=most_common_reason
        )
    
    async def get_moderator_stats(self, moderator_id: str) -> dict:
        """Get individual moderator stats"""
        
        reviews_by_mod = [r for r in self.reviews.values() if r.reviewer_id == moderator_id]
        
        approved = sum(1 for r in reviews_by_mod if r.status == UploadStatus.APPROVED)
        rejected = sum(1 for r in reviews_by_mod if r.status == UploadStatus.REJECTED)
        
        return {
            "moderator_id": moderator_id,
            "total_reviews": len(reviews_by_mod),
            "approved": approved,
            "rejected": rejected,
            "approval_rate": approved / len(reviews_by_mod) if reviews_by_mod else 0
        }
    
    # ===================== DASHBOARD =====================
    
    async def get_moderation_dashboard(self) -> dict:
        """Complete moderation dashboard"""
        
        stats = await self.get_moderation_stats()
        
        return {
            "queue_stats": {
                "pending": len(self.pending_queue),
                "flagged": len(self.flagged_queue),
                "appeals": len(self.appeal_queue)
            },
            "overall_stats": {
                "total_uploads": stats.total_uploads,
                "total_reviews": stats.total_reviews,
                "total_approved": stats.total_approved,
                "total_rejected": stats.total_rejected,
                "total_flagged": stats.total_flagged,
                "approval_rate": f"{stats.approval_rate * 100:.1f}%",
                "average_review_time_minutes": f"{stats.average_review_time_minutes:.1f}"
            },
            "moderators": self.moderators,
            "pending_uploads": len(self.pending_queue),
            "flagged_uploads": len(self.flagged_queue),
            "appeals_pending": len(self.appeal_queue)
        }
