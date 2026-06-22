import bitchute
import time
import pandas as pd
import os
from bitchute.utils import DataExporter

# Initialize API client
api = bitchute.BitChuteAPI(verbose=True)

CHANNEL_ID = "K6nAl36WWumd"

# ============================================
# USER CONFIGURATION - EDIT THESE VALUES
# ============================================
START_VIDEO = 1      # Starting position (1 = first video in the list)
END_VIDEO = 50        # Ending position
ORDER_BY = 'popular'   # Options: 'latest', 'oldest', 'popular'
# ============================================

print(f"🔍 Fetching videos from channel: {CHANNEL_ID}")
print(f"📊 Range: Position #{START_VIDEO} to #{END_VIDEO} (ordered by {ORDER_BY})")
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
    print(f"📹 Videos to fetch: {videos_to_fetch} (positions #{START_VIDEO} to #{END_VIDEO})")
    print("=" * 60)
    
    # IMPORTANT: The API returns most recent first.
    # We need to fetch enough videos to cover the range
    print(f"\n📹 Fetching {END_VIDEO} videos (to cover positions up to #{END_VIDEO})...")
    print("ℹ️  This may take a few minutes depending on the number of videos.")
    
    try:
        # Fetch videos using the limit parameter
        # We need to fetch at least END_VIDEO videos to get the range
        all_videos = api.get_channel_videos(
            CHANNEL_ID, 
            limit=END_VIDEO,  # Fetch enough to cover our range
            order_by=ORDER_BY,
            include_details=False
        )
        
        if all_videos.empty:
            print("❌ No videos found!")
            exit(1)
        
        total_fetched = len(all_videos)
        print(f"✅ Fetched {total_fetched} videos")
        
        # Now slice to the requested range (0-based indexing)
        start_idx = START_VIDEO - 1
        end_idx = END_VIDEO  # Slicing is exclusive on the end
        
        # Slice the DataFrame
        if start_idx < 0:
            start_idx = 0
        if end_idx > len(all_videos):
            end_idx = len(all_videos)
        
        videos_df = all_videos.iloc[start_idx:end_idx].copy()
        
        print(f"\n✅ Filtered to range: {len(videos_df)} videos (positions #{START_VIDEO} to #{END_VIDEO})")
        
        # Display statistics
        print("\n📊 Video Statistics:")
        print(f"   Fetched: {len(videos_df)} videos")
        print(f"   Range: #{START_VIDEO} to #{END_VIDEO}")
        print(f"   Order: {ORDER_BY}")
        
        # Show sample of fetched videos
        if not videos_df.empty:
            print("\n📋 First 5 videos in range:")
            for idx, (_, video) in enumerate(videos_df.head(5).iterrows()):
                title = video.get('title', 'Unknown')[:60]
                views = video.get('view_count', 'N/A')
                print(f"   {START_VIDEO + idx}. {title}... ({views} views)")
            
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
                if os.path.exists(filename):
                    file_size = os.path.getsize(filename)
                    size_str = f"{file_size/1024:.1f} KB" if file_size < 1024*1024 else f"{file_size/1024/1024:.1f} MB"
                    print(f"   📄 {format_type.upper()}: {filename} ({size_str})")
                else:
                    print(f"   📄 {format_type.upper()}: {filename}")
            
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
                f.write(f"Order: {ORDER_BY}\n")
                f.write(f"Videos Fetched: {len(videos_df)}\n")
                f.write(f"Exported: {timestamp}\n")
            
            print(f"   📝 Summary: {summary_file}")
            
            print("\n🎉 Export complete!")
            print(f"📊 Fetched {len(videos_df)} videos (positions #{START_VIDEO} to #{END_VIDEO})")
        else:
            print("❌ No videos in the specified range")
            
    except Exception as e:
        print(f"❌ Error fetching videos: {e}")
        import traceback
        traceback.print_exc()

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

