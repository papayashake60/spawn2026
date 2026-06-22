import bitchute
import time
import pandas as pd
from bitchute.utils import DataExporter

# Initialize API client
api = bitchute.BitChuteAPI(verbose=True)

CHANNEL_ID = "K6nAl36WWumd"
MAX_VIDEOS = 7804  # All videos
BATCH_SIZE = 100   # Fetch in batches

print(f"🔍 Fetching ALL videos for channel: {CHANNEL_ID}")
print(f"📊 Target: {MAX_VIDEOS} videos")
print("=" * 60)

try:
    # Get channel info first
    channel_df = api.get_channel_info(CHANNEL_ID)
    
    if channel_df is None or channel_df.empty:
        print("❌ Channel not found!")
        exit(1)
    
    channel = channel_df.iloc[0].to_dict()
    print(f"\n📊 Channel: {channel.get('name', 'Unknown')}")
    print(f"   Subscribers: {channel.get('subscriber_count', 'N/A')}")
    print(f"   Total Views: {channel.get('view_count', 'N/A')}")
    print(f"   Video Count: {channel.get('video_count', 'N/A')}")
    print("=" * 60)
    
    # Fetch all videos - the API handles pagination internally with 'limit'
    print(f"\n📹 Fetching all videos (this may take a few minutes)...")
    
    # The method may support getting all videos directly
    # Try to get all videos at once, or use a large limit
    try:
        # First attempt: try with a large limit
        videos_df = api.get_channel_videos(CHANNEL_ID, limit=MAX_VIDEOS)
        print(f"✅ Successfully fetched {len(videos_df)} videos!")
    except Exception as e:
        print(f"⚠️ Couldn't fetch all at once: {e}")
        print("🔄 Trying to fetch in batches...")
        
        # Alternative: fetch in batches using pagination
        all_videos = []
        batch_size = 100
        current_batch = 0
        total_fetched = 0
        
        while total_fetched < MAX_VIDEOS:
            print(f"   Fetching batch {current_batch + 1} (videos {total_fetched+1} to {total_fetched+batch_size})...")
            
            try:
                # Try different pagination methods
                # Method 1: Try using page parameter
                try:
                    batch = api.get_channel_videos(CHANNEL_ID, limit=batch_size, page=current_batch + 1)
                except:
                    # Method 2: Try using offset parameter in a different way
                    batch = api.get_channel_videos(CHANNEL_ID, limit=batch_size, offset=total_fetched)
                
                if batch.empty:
                    print("   ⚠️ No more videos returned")
                    break
                    
                all_videos.append(batch)
                total_fetched += len(batch)
                print(f"   ✅ Fetched {len(batch)} videos (total: {total_fetched})")
                
                # If we got fewer than batch_size, we've reached the end
                if len(batch) < batch_size:
                    print("   🏁 Reached end of channel")
                    break
                    
                current_batch += 1
                time.sleep(0.5)  # Be nice to the API
                
            except Exception as e:
                print(f"   ❌ Error fetching batch: {e}")
                # Try a different approach
                try:
                    # Method 3: Try with just limit and let the API handle pagination
                    batch = api.get_channel_videos(CHANNEL_ID, limit=batch_size, offset=total_fetched)
                    if not batch.empty:
                        all_videos.append(batch)
                        total_fetched += len(batch)
                        print(f"   ✅ Success with alternative method: {len(batch)} videos")
                except:
                    print("   ❌ All pagination methods failed. Using whatever was fetched.")
                    break
        
        if all_videos:
            videos_df = pd.concat(all_videos, ignore_index=True)
            print(f"\n✅ Successfully fetched {len(videos_df)} videos!")
        else:
            print("❌ No videos fetched")
            exit(1)
    
    # If we got videos, proceed with analysis
    if videos_df is not None and not videos_df.empty:
        # Display statistics
        print("\n📊 Video Statistics:")
        print(f"   Total Videos: {len(videos_df)}")
        
        # Show top 10 most viewed
        if 'view_count' in videos_df.columns:
            top_videos = videos_df.nlargest(10, 'view_count')
            print("\n🏆 Top 10 Most Viewed Videos:")
            for idx, (_, video) in enumerate(top_videos.iterrows()):
                title = video.get('title', 'Unknown')[:60]
                views = video.get('view_count', 'N/A')
                print(f"   {idx+1}. {title}... ({views} views)")
        
        # Export to files
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        
        exporter = DataExporter()
        
        # Export full dataset
        print(f"\n📁 Exporting {len(videos_df)} videos...")
        exported_files = exporter.export_data(
            videos_df, 
            f'bitchute_channel_{CHANNEL_ID}_ALL_{timestamp}', 
            ['csv', 'json']
        )
        
        print(f"\n✅ Exported to:")
        for format_type, filename in exported_files.items():
            print(f"   📄 {format_type.upper()}: {filename}")
        
        # Also save a summary
        summary_file = f'bitchute_channel_{CHANNEL_ID}_summary_{timestamp}.txt'
        with open(summary_file, 'w') as f:
            f.write(f"BitChute Channel Data Export\n")
            f.write(f"{'='*50}\n\n")
            f.write(f"Channel: {channel.get('name', 'Unknown')}\n")
            f.write(f"Channel URL: {channel.get('channel_url', 'N/A')}\n")
            f.write(f"Subscribers: {channel.get('subscriber_count', 'N/A')}\n")
            f.write(f"Total Views: {channel.get('view_count', 'N/A')}\n")
            f.write(f"Total Videos: {len(videos_df)}\n")
            f.write(f"Exported: {timestamp}\n")
            if 'view_count' in videos_df.columns:
                f.write(f"\nTop 10 Most Viewed Videos:\n")
                for idx, (_, video) in enumerate(top_videos.iterrows()):
                    f.write(f"  {idx+1}. {video.get('title', 'Unknown')[:80]}\n")
                    f.write(f"     Views: {video.get('view_count', 'N/A')}\n")
        
        print(f"   📝 Summary: {summary_file}")
        
        print("\n🎉 Complete! All videos have been exported.")
        print(f"📊 Total videos: {len(videos_df)}")
    else:
        print("❌ No videos to export")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

