#!/usr/bin/env python3
"""
SKYLOX ARCHIVE.ORG SETUP GUIDE
Complete instructions for configuring Archive.org S3 API
for uploading avatars, games, and content
"""

SETUP_INSTRUCTIONS = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║              SKYLOX ARCHIVE.ORG S3 API SETUP (FOR RALAX2024)                ║
║                                                                              ║
║  Complete guide to enable content uploads from Skylox to Internet Archive   ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 1: CREATE ARCHIVE.ORG ACCOUNT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Go to: https://archive.org/account/register.php
2. Fill in:
   • Email: alexmongillo30@gmail.com
   • Username: Ralax2024 (or your preferred username)
   • Password: (choose a strong password)
   • Screenname: Skylox Admin
3. Verify email
4. Login to https://archive.org

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 2: GENERATE S3 API CREDENTIALS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Go to: https://archive.org/account/s3.php
2. Click "Generate new credentials"
3. You'll see:
   ✓ Access Key ID (copy this)
   ✓ Secret Access Key (copy this)

IMPORTANT: Save these somewhere safe!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 3: CONFIGURE SKYLOX
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Create file: .env (in Skylox root folder)

Content:
───────────────────────────────────────────────────────────────────────────────
ARCHIVE_ACCESS_KEY=YOUR_ACCESS_KEY_HERE
ARCHIVE_SECRET_KEY=YOUR_SECRET_KEY_HERE
───────────────────────────────────────────────────────────────────────────────

Replace:
- YOUR_ACCESS_KEY_HERE = (paste your Access Key ID)
- YOUR_SECRET_KEY_HERE = (paste your Secret Access Key)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 4: LOAD CREDENTIALS IN SKYLOX
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

In main_v2.py:

import os
from dotenv import load_dotenv

load_dotenv()  # Load .env file

engine = SkyloxEngine(
    archive_access_key=os.getenv("ARCHIVE_ACCESS_KEY"),
    archive_secret_key=os.getenv("ARCHIVE_SECRET_KEY")
)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 5: TEST UPLOAD
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Run:
    python main_v2.py

If successful, you'll see:
    ✅ Archive.org configured
    ✅ Upload submitted for moderation

If failed:
    ❌ Check your credentials
    ❌ Make sure S3 API is enabled on archive.org

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
WHAT HAPPENS WHEN USERS UPLOAD
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1️⃣  User uploads avatar/game
        ↓
2️⃣  File goes to Archive.org using YOUR API
        ↓
3️⃣  Gets permanent URL: https://archive.org/download/skylox-avatar-...
        ↓
4️⃣  Listing goes to Skylox marketplace as PENDING_MODERATION
        ↓
5️⃣  YOU (admin) see it in moderation dashboard
        ↓
6️⃣  YOU approve or reject
        ↓
7️⃣  If approved → visible in marketplace
        ↓
8️⃣  Players can download from Archive.org
        ↓
9️⃣  Creator gets paid in Nubix!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MODERATION INTERFACE (FOR YOU - RALAX2024)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Check pending uploads:
```python
pending = await engine.admin_get_pending_uploads("Ralax2024")
```

Approve upload:
```python
result = await engine.admin_approve_upload(
    "Ralax2024",
    upload_id,
    "Looks good!"
)
```

Reject upload:
```python
result = await engine.admin_reject_upload(
    "Ralax2024",
    upload_id,
    "inappropriate_content",
    "Contains inappropriate materials"
)
```

Get dashboard:
```python
dashboard = await engine.admin_get_moderation_dashboard("Ralax2024")
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
COSTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Archive.org S3 API: FREE ✅

Bandwidth cost: FREE for non-commercial use ✅

Your profit model:
- Players upload content (free)
- Content stored on Archive (free)
- You moderate (keep quality high)
- Players can download (free from Archive)
- You take 10% commission on marketplace sales
- Creator gets 90%

Everyone wins! 🚀

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TROUBLESHOOTING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Problem: "Archive uploader not configured"
Solution: Check .env file exists and has correct credentials

Problem: "HTTP 403 - Access Denied"
Solution: Your API credentials are invalid. Regenerate on archive.org

Problem: "HTTP 500"
Solution: Archive.org server error - try again later

Problem: "Connection timeout"
Solution: Check your internet connection

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FEATURES ENABLED WITH THIS SETUP
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ Players upload avatars
✅ Players upload games
✅ Permanent Archive.org URLs
✅ Content moderation queue
✅ Admin approval dashboard
✅ Marketplace with approved items only
✅ Creator earnings in Nubix
✅ Download tracking
✅ Rating system

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PYTHON CODE TO START
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

import asyncio
import os
from dotenv import load_dotenv
from main_v2 import SkyloxEngine

async def main():
    # Load credentials from .env
    load_dotenv()
    
    # Create engine
    engine = SkyloxEngine(
        archive_access_key=os.getenv("ARCHIVE_ACCESS_KEY"),
        archive_secret_key=os.getenv("ARCHIVE_SECRET_KEY")
    )
    
    # Initialize
    await engine.initialize()
    
    # Create player
    await engine.create_player("TestPlayer")
    
    # Upload avatar
    with open("avatar.glb", "rb") as f:
        result = await engine.player_upload_avatar(
            player_id="player_0",
            avatar_name="My Avatar",
            price=100.0,
            file_data=f.read()
        )
    
    print(f"Upload ID: {result['upload_id']}")
    print(f"Status: {result['status']}")
    
    # Check moderation queue
    pending = await engine.admin_get_pending_uploads("Ralax2024")
    print(f"Pending uploads: {pending['count']}")
    
    # Approve
    await engine.admin_approve_upload(
        "Ralax2024",
        result['upload_id']
    )
    
    # Now it's available in marketplace!
    marketplace = await engine.search_marketplace()
    print(f"Items in marketplace: {marketplace['count']}")

asyncio.run(main())

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

READY? 

1. Create Archive.org account
2. Get S3 API credentials
3. Create .env file with credentials
4. Run main_v2.py
5. Test upload
6. Approve via dashboard
7. Launch! 🚀

Questions? Check moderation.py and economy_v2.py for documentation.
"""

if __name__ == "__main__":
    print(SETUP_INSTRUCTIONS)
