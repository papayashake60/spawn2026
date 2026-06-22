import bitchute
import time

# Initialize API client
api = bitchute.BitChuteAPI(verbose=True)

CHANNEL_ID = "K6nAl36WWumd"
MAX_VIDEOS = 100

print(f"🔍 Fetching channel info for ID: {CHANNEL_ID}")

try:
    # Get channel info
    channel_df = api.get_channel_info(CHANNEL_ID)
    
    if channel_df is None or channel_df.empty:
        print("❌ Channel not found!")
    else:
        # Get the first row as a dictionary
        channel = channel_df.iloc[0].to_dict()
        
        print("\n📊 Channel Information:")
        print(f"   Channel Name: {channel.get('name', 'Unknown')}")
        print(f"   Channel URL: {channel.get('channel_url', 'N/A')}")
        print(f"   URL Slug: {channel.get('url_slug', 'N/A')}")
        print(f"   Subscribers: {channel.get('subscriber_count', 'N/A')}")
        print(f"   Total Views: {channel.get('view_count', 'N/A')}")
        print(f"   Video Count: {channel.get('video_count', 'N/A')}")
        print(f"   Category: {channel.get('category', 'N/A')}")
        print(f"   Verified: {channel.get('is_verified', 'N/A')}")
        print(f"   Created: {channel.get('created_date', 'N/A')}")
        
        # Show description if available
        if channel.get('description'):
            desc = str(channel['description'])[:300]
            print(f"   Description: {desc}...")
        
        print("\n" + "="*50)
        print(f"\n📹 Fetching up to {MAX_VIDEOS} videos...")
        print("-" * 50)
        
        # Get videos
        videos = api.get_channel_videos(CHANNEL_ID, limit=MAX_VIDEOS)
        
        if videos.empty:
            print("❌ No videos found")
        else:
            print(f"\n✅ Found {len(videos)} videos:\n")
            
            for idx, video in videos.iterrows():
                vid = video.to_dict()
                
                title = vid.get('title', 'Unknown Title')
                views = vid.get('view_count', 'N/A')
                
                # Get video URL (might be 'url' or 'video_url' in video DataFrame)
                video_url = vid.get('url', vid.get('video_url', f"https://www.bitchute.com/video/{vid.get('id', 'unknown')}/"))
                
                published = vid.get('published_date', vid.get('date', vid.get('created_at', 'N/A')))
                
                print(f"  {idx+1}. {title}")
                print(f"     👁️ Views: {views}")
                print(f"     📅 Published: {published}")
                print(f"     🔗 {video_url}")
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

