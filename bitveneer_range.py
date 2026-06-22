import bitchute
import time
import pandas as pd
from bitchute.utils import DataExporter

# Initialize API client
api = bitchute.BitChuteAPI(verbose=True)

CHANNEL_ID = "K6nAl36WWumd"

# ============================================
# USER CONFIGURATION - EDIT THESE VALUES
# ============================================
START_VIDEO = 1      # Starting position (1 = first video)
END_VIDEO = 50        # Ending position (max 7804)
MAX_PER_BATCH = 50    # Videos per batch (max 50)
# ============================================

print(f"🔍 Fetching videos from channel: {CHANNEL_ID}")
print(f"📊 Range: Video #{START_VIDEO} to #{END_VIDEO}")
print("=" * 60)

try:
    # Get channel info first
    channel_df = api.get_channel_info(CHANNEL_ID)
    
    if channel_df is None or channel_df.empty:
        print("❌ Channel not found!")
        exit(1)
    
    channel = channel_df.iloc[0].to_dict()
    total_available = channel.get('video_count', 0)
    
    print(f"\n📊 Channel: {channel.get('name', 'Unknown')}")
    print(f"   Subscribers: {channel.get('subscriber_count', 'N/A')}")
    print(f"   Total Views: {channel.get('view_count', 'N/A')}")
    print(f"   Total Videos Available: {total_available}")
    
    # Validate range
    if START_VIDEO < 1:
        print(f"⚠️ START_VIDEO adjusted from {START_VIDEO} to 1 (minimum)")
        START_VIDEO = 1
    
    if END_VIDEO > total_available:
        print(f"⚠️ END_VIDEO adjusted from {END_VIDEO} to {total_available} (maximum)")
        END_VIDEO = total_available
    
    if START_VIDEO > END_VIDEO:
        print(f"❌ ERROR: START_VIDEO ({START_VIDEO}) cannot be greater than END_VIDEO ({END_VIDEO})")
        exit(1)
    
    videos_to_fetch = END_VIDEO - START_VIDEO + 1
    print(f"📹 Videos to fetch: {videos_to_fetch} (#{START_VIDEO} to #{END_VIDEO})")
    print("=" * 60)
    
    # Calculate offsets (API uses 0-based indexing)
    start_offset = START_VIDEO - 1
    end_offset = END_VIDEO - 1
    
    # Determine batch size (max 50 per API call)
    batch_size = min(MAX_PER_BATCH, 50)  # API limit is 50
    print(f"\n📦 Batch size: {batch_size} videos per request")
    
    # Fetch videos in batches
    all_videos = []
    current_offset = start_offset
    total_fetched = 0
    
    while current_offset <= end_offset:
        # Calculate how many to fetch in this batch
        remaining = end_offset - current_offset + 1
        current_batch_size = min(batch_size, remaining)
        
        print(f"\n🔄 Fetching batch: videos {current_offset + 1} to {current_offset + current_batch_size}")
        print(f"   (Offset: {current_offset}, Limit: {current_batch_size})")
        
        try:
            # Fetch the batch
            batch = api.get_channel_videos(
                CHANNEL_ID, 
                limit=current_batch_size, 
                offset=current_offset
            )
            
            if batch.empty:
                print("   ⚠️ No more videos returned")
                break
            
            all_videos.append(batch)
            total_fetched += len(batch)
            print(f"   ✅ Fetched {len(batch)} videos (total: {total_fetched})")
            
            # Move to next batch
            current_offset += current_batch_size
            
            # Be nice to the API
            if current_offset <= end_offset:
                time.sleep(0.5)
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            # Try alternative method
            try:
                print("   🔄 Trying alternative method...")
                batch = api.get_channel_videos(CHANNEL_ID, limit=current_batch_size, page=current_offset//batch_size + 1)
                if not batch.empty:
                    all_videos.append(batch)
                    total_fetched += len(batch)
                    current_offset += len(batch)
                    print(f"   ✅ Alternative method succeeded: {len(batch)} videos")
                else:
                    break
            except Exception as e2:
                print(f"   ❌ Alternative method also failed: {e2}")
                break
    
    # Combine all batches
    if all_videos:
        videos_df = pd.concat(all_videos, ignore_index=True)
        print(f"\n✅ Successfully fetched {len(videos_df)} videos!")
    else:
        print("❌ No videos fetched")
        exit(1)
    
    # Display statistics
    print("\n📊 Video Statistics:")
    print(f"   Fetched: {len(videos_df)} videos")
    print(f"   Range: #{START_VIDEO} to #{END_VIDEO}")
    
    # Show sample of fetched videos
    print("\n📋 Sample of fetched videos:")
    for idx, (_, video) in enumerate(videos_df.head(5).iterrows()):
        title = video.get('title', 'Unknown')[:60]
        views = video.get('view_count', 'N/A')
        print(f"   {idx+1}. {title}... ({views} views)")
    
    if len(videos_df) > 5:
        print(f"   ... and {len(videos_df) - 5} more")
    
    # Export to files
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    
    exporter = DataExporter()
    
    # Generate filename with range info
    file_prefix = f'bitchute_channel_{CHANNEL_ID}_{START_VIDEO}-{END_VIDEO}_{timestamp}'
    
    print(f"\n📁 Exporting {len(videos_df)} videos...")
    exported_files = exporter.export_data(
        videos_df, 
        file_prefix, 
        ['csv', 'json']
    )
    
    print(f"\n✅ Exported to:")
    for format_type, filename in exported_files.items():
        file_size = os.path.getsize(filename) if os.path.exists(filename) else 0
        size_str = f"{file_size/1024:.1f} KB" if file_size < 1024*1024 else f"{file_size/1024/1024:.1f} MB"
        print(f"   📄 {format_type.upper()}: {filename} ({size_str})")
    
    # Save a summary
    summary_file = f'bitchute_channel_{CHANNEL_ID}_{START_VIDEO}-{END_VIDEO}_summary_{timestamp}.txt'
    with open(summary_file, 'w') as f:
        f.write(f"BitChute Channel Data Export - Range {START_VIDEO}-{END_VIDEO}\n")
        f.write(f"{'='*60}\n\n")
        f.write(f"Channel: {channel.get('name', 'Unknown')}\n")
        f.write(f"Channel URL: {channel.get('channel_url', 'N/A')}\n")
        f.write(f"Subscribers: {channel.get('subscriber_count', 'N/A')}\n")
        f.write(f"Total Views: {channel.get('view_count', 'N/A')}\n")
        f.write(f"Total Videos Available: {total_available}\n")
        f.write(f"\nFetched Range: #{START_VIDEO} to #{END_VIDEO}\n")
        f.write(f"Videos Fetched: {len(videos_df)}\n")
        f.write(f"Exported: {timestamp}\n")
        
        if 'view_count' in videos_df.columns:
            top_videos = videos_df.nlargest(5, 'view_count')
            f.write(f"\nTop 5 Most Viewed in Range:\n")
            for idx, (_, video) in enumerate(top_videos.iterrows()):
                f.write(f"  {idx+1}. {video.get('title', 'Unknown')[:80]}\n")
                f.write(f"     Views: {video.get('view_count', 'N/A')}\n")
    
    print(f"   📝 Summary: {summary_file}")
    
    print("\n🎉 Export complete!")
    print(f"📊 Fetched {len(videos_df)} videos (range #{START_VIDEO} to #{END_VIDEO})")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

