import bitchute
import time
import pandas as pd

# Initialize API client
api = bitchute.BitChuteAPI(verbose=True)

# Your channel ID
CHANNEL_ID = "K6nAl36WWumd"
MAX_VIDEOS = 100

print(f"🔍 Fetching channel info for ID: {CHANNEL_ID}")

try:
    # Get channel info directly by ID (returns a DataFrame)
    channel_df = api.get_channel_info(CHANNEL_ID)
    
    if channel_df is None or channel_df.empty:
        print("❌ Channel not found!")
        print("💡 The channel ID might be invalid or the channel might be private.")
    else:
        # Access the first row of the DataFrame
        channel = channel_df.iloc[0]
        
        print(f"\n📊 Channel: {channel['name']}")
        print(f"   URL: {channel['url']}")
        print(f"   Subscribers: {channel.get('subscriber_count', 'N/A')}")
        
        # Get description if available
        if 'description' in channel and channel['description']:
            desc = str(channel['description'])
            print(f"   Description: {desc[:200]}...")
        
        print(f"\n📹 Fetching up to {MAX_VIDEOS} videos from this channel...")
        print("-" * 50)
        
        # Get videos from the channel
        videos = api.get_channel_videos(CHANNEL_ID, limit=MAX_VIDEOS)
        
        if videos.empty:
            print("❌ No videos found for this channel")
            print("💡 The channel might have no public videos or be empty.")
        else:
            print(f"\n✅ Found {len(videos)} videos:\n")
            
            # Display videos
            for idx, video in videos.iterrows():
                title = video.get('title', 'Unknown Title')
                views = video.get('view_count', 'N/A')
                url = video.get('url', 'N/A')
                published = video.get('published_date', 'N/A')
                
                print(f"  {idx+1}. {title}")
                print(f"     👁️ Views: {views}")
                print(f"     📅 Published: {published}")
                print(f"     🔗 {url}")
                print()
            
            # Export to files
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            
            from bitchute.utils import DataExporter
            exporter = DataExporter()
            
            exported_files = exporter.export_data(
                videos, 
                f'bitchute_channel_{CHANNEL_ID}_{timestamp}', 
                ['csv', 'json']
            )
            
            print(f"📁 Exported data to: {exported_files}")
            
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
