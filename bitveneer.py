import bitchute
import pandas as pd
import time

# Initialize API client
api = bitchute.BitChuteAPI(verbose=True)

# ============================================
# CONFIGURATION - EDIT THESE VALUES
# ============================================
CHANNEL_NAME = "https://old.bitchute.com/channel/K6nAl36WWumd/"  # etuhc85  channel name
MAX_VIDEOS = 20  # How many videos to fetch
# ============================================

print(f"🔍 Searching for channel: {CHANNEL_NAME}")

try:
    # Search for your channel
    channels = api.search_channels(CHANNEL_NAME, limit=10)
    
    if channels.empty:
        print("❌ No channels found!")
        print("💡 Tip: Try a different channel name or check the spelling.")
    else:
        print(f"\n📊 Found {len(channels)} matching channels:")
        
        # Display all found channels
        for idx, channel in channels.iterrows():
            print(f"\n  {idx+1}. {channel.name}")
            print(f"     URL: {channel.url}")
            print(f"     Subscribers: {channel.subscriber_count if hasattr(channel, 'subscriber_count') else 'N/A'}")
            print(f"     ID: {channel.id if hasattr(channel, 'id') else 'N/A'}")
        
        # Use the first result
        channel_id = channels.iloc[0].id
        channel_name = channels.iloc[0].name
        
        print(f"\n📹 Fetching up to {MAX_VIDEOS} videos from: {channel_name}")
        print("-" * 50)
        
        # Get videos from the channel
        videos = api.get_channel_videos(channel_id, limit=MAX_VIDEOS)
        
        if videos.empty:
            print("❌ No videos found for this channel")
        else:
            print(f"\n✅ Found {len(videos)} videos:\n")
            
            # Display videos
            for idx, video in videos.iterrows():
                title = video.title if hasattr(video, 'title') else 'Unknown Title'
                views = video.view_count if hasattr(video, 'view_count') else 'N/A'
                url = video.url if hasattr(video, 'url') else 'N/A'
                
                print(f"  {idx+1}. {title}")
                print(f"     👁️ Views: {views}")
                print(f"     🔗 URL: {url}")
                print()
            
            # Export to files
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            csv_file = f"bitchute_videos_{timestamp}.csv"
            json_file = f"bitchute_videos_{timestamp}.json"
            
            # Export using the package's exporter
            from bitchute.utils import DataExporter
            exporter = DataExporter()
            
            exported_files = exporter.export_data(
                videos, 
                f'bitchute_channel_{channel_name}_{timestamp}', 
                ['csv', 'json']
            )
            
            print(f"📁 Exported data to: {exported_files}")
            
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
