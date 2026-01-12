"""
Simple WebSocket test client to verify streaming functionality.
"""
import asyncio
import websockets
import json

async def test_websocket():
    uri = "ws://localhost:8000/ws/predictions"
    
    print(f"Connecting to {uri}...")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✓ Connected!")
            
            # Receive welcome message
            message = await websocket.recv()
            print(f"\n📨 Welcome: {message}\n")
            
            # Listen for predictions
            print("🔊 Listening for predictions (press Ctrl+C to stop)...\n")
            
            count = 0
            async for message in websocket:
                data = json.loads(message)
                
                if data.get("type") == "prediction":
                    count += 1
                    prediction = data["data"]
                    fuzzy = prediction.get("fuzzy_assessment", {})
                    
                    print(f"[{count}] {prediction.get('city', 'Unknown')}: "
                          f"{fuzzy.get('severity_label', 'N/A')} "
                          f"({fuzzy.get('severity_score', 0):.1f}/100)")
                    
                    if count >= 10:
                        print("\n✓ Received 10 predictions, test successful!")
                        break
                
                elif data.get("type") == "connected":
                    print(f"✓ Server confirmed: {data.get('message')}")
    
    except websockets.exceptions.WebSocketException as e:
        print(f"❌ WebSocket error: {e}")
        print("\n💡 Make sure the API server is running:")
        print("   docker-compose up model-api")
    except ConnectionRefusedError:
        print(f"❌ Connection refused to {uri}")
        print("\n💡 Make sure the API server is running on port 8081")
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")


if __name__ == "__main__":
    asyncio.run(test_websocket())
