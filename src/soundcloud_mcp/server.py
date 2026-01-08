"""SoundCloud MCP Server - Upload and manage SoundCloud tracks."""

import os
import asyncio
from pathlib import Path
from typing import Any, Optional
import httpx
from mcp.server import Server
from mcp.types import Tool, TextContent
from pydantic import BaseModel, Field


class SoundCloudConfig(BaseModel):
    """SoundCloud API configuration."""

    client_id: str = Field(default_factory=lambda: os.getenv("SOUNDCLOUD_CLIENT_ID", ""))
    client_secret: str = Field(default_factory=lambda: os.getenv("SOUNDCLOUD_CLIENT_SECRET", ""))
    oauth_token: str = Field(default_factory=lambda: os.getenv("SOUNDCLOUD_OAUTH_TOKEN", ""))


class SoundCloudClient:
    """Client for SoundCloud API v2."""

    BASE_URL = "https://api.soundcloud.com"

    def __init__(self, config: SoundCloudConfig):
        self.config = config
        self.client = httpx.AsyncClient(timeout=60.0)

    async def upload_track(
        self,
        file_path: str,
        title: str,
        description: Optional[str] = None,
        genre: Optional[str] = None,
        tag_list: Optional[str] = None,
        sharing: str = "public",
        license: str = "all-rights-reserved",
    ) -> dict[str, Any]:
        """
        Upload a track to SoundCloud.

        Args:
            file_path: Path to audio file (MP3, WAV, FLAC, etc.)
            title: Track title
            description: Track description
            genre: Music genre
            tag_list: Space-separated tags
            sharing: "public", "private", or "unlisted"
            license: License type (e.g., "all-rights-reserved", "cc-by", "cc-by-sa")

        Returns:
            dict with track info including permalink_url
        """
        if not self.config.oauth_token:
            raise ValueError("SOUNDCLOUD_OAUTH_TOKEN not configured")

        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise FileNotFoundError(f"Audio file not found: {file_path}")

        # Prepare track metadata
        track_data = {
            "track[title]": title,
            "track[sharing]": sharing,
            "track[license]": license,
        }

        if description:
            track_data["track[description]"] = description
        if genre:
            track_data["track[genre]"] = genre
        if tag_list:
            track_data["track[tag_list]"] = tag_list

        # Upload file
        with open(file_path, "rb") as audio_file:
            files = {"track[asset_data]": (file_path_obj.name, audio_file, "audio/*")}

            response = await self.client.post(
                f"{self.BASE_URL}/tracks",
                params={"oauth_token": self.config.oauth_token},
                data=track_data,
                files=files,
            )
            response.raise_for_status()

        return response.json()

    async def get_track(self, track_id: int) -> dict[str, Any]:
        """Get track information."""
        if not self.config.oauth_token:
            raise ValueError("SOUNDCLOUD_OAUTH_TOKEN not configured")

        response = await self.client.get(
            f"{self.BASE_URL}/tracks/{track_id}",
            params={"oauth_token": self.config.oauth_token},
        )
        response.raise_for_status()
        return response.json()

    async def delete_track(self, track_id: int) -> dict[str, Any]:
        """Delete a track."""
        if not self.config.oauth_token:
            raise ValueError("SOUNDCLOUD_OAUTH_TOKEN not configured")

        response = await self.client.delete(
            f"{self.BASE_URL}/tracks/{track_id}",
            params={"oauth_token": self.config.oauth_token},
        )
        response.raise_for_status()
        return {"success": True, "track_id": track_id}

    async def list_my_tracks(self, limit: int = 50) -> list[dict[str, Any]]:
        """List current user's tracks."""
        if not self.config.oauth_token:
            raise ValueError("SOUNDCLOUD_OAUTH_TOKEN not configured")

        response = await self.client.get(
            f"{self.BASE_URL}/me/tracks",
            params={
                "oauth_token": self.config.oauth_token,
                "limit": limit,
            },
        )
        response.raise_for_status()
        return response.json()

    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()


# Initialize MCP server
app = Server("soundcloud-mcp")
config = SoundCloudConfig()
sc_client = SoundCloudClient(config)


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available SoundCloud tools."""
    return [
        Tool(
            name="upload_track",
            description="Upload an audio file to SoundCloud",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to audio file (MP3, WAV, FLAC)",
                    },
                    "title": {
                        "type": "string",
                        "description": "Track title",
                    },
                    "description": {
                        "type": "string",
                        "description": "Track description (optional)",
                    },
                    "genre": {
                        "type": "string",
                        "description": "Music genre (optional)",
                    },
                    "tag_list": {
                        "type": "string",
                        "description": "Space-separated tags (optional)",
                    },
                    "sharing": {
                        "type": "string",
                        "enum": ["public", "private", "unlisted"],
                        "default": "public",
                        "description": "Track visibility",
                    },
                    "license": {
                        "type": "string",
                        "enum": [
                            "all-rights-reserved",
                            "cc-by",
                            "cc-by-sa",
                            "cc-by-nd",
                            "cc-by-nc",
                            "cc-by-nc-sa",
                            "cc-by-nc-nd",
                            "no-rights-reserved",
                        ],
                        "default": "all-rights-reserved",
                        "description": "License type",
                    },
                },
                "required": ["file_path", "title"],
            },
        ),
        Tool(
            name="get_track",
            description="Get information about a SoundCloud track",
            inputSchema={
                "type": "object",
                "properties": {
                    "track_id": {
                        "type": "integer",
                        "description": "SoundCloud track ID",
                    },
                },
                "required": ["track_id"],
            },
        ),
        Tool(
            name="delete_track",
            description="Delete a track from SoundCloud",
            inputSchema={
                "type": "object",
                "properties": {
                    "track_id": {
                        "type": "integer",
                        "description": "SoundCloud track ID to delete",
                    },
                },
                "required": ["track_id"],
            },
        ),
        Tool(
            name="list_my_tracks",
            description="List your SoundCloud tracks",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "default": 50,
                        "description": "Maximum number of tracks to return",
                    },
                },
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "upload_track":
            result = await sc_client.upload_track(
                file_path=arguments["file_path"],
                title=arguments["title"],
                description=arguments.get("description"),
                genre=arguments.get("genre"),
                tag_list=arguments.get("tag_list"),
                sharing=arguments.get("sharing", "public"),
                license=arguments.get("license", "all-rights-reserved"),
            )

            permalink_url = result.get("permalink_url", "N/A")
            track_id = result.get("id", "N/A")

            return [
                TextContent(
                    type="text",
                    text=f"✓ Track uploaded successfully!\n\n"
                         f"Title: {result.get('title')}\n"
                         f"Track ID: {track_id}\n"
                         f"URL: {permalink_url}\n"
                         f"Duration: {result.get('duration', 0) / 1000:.1f}s\n"
                         f"State: {result.get('state', 'unknown')}",
                )
            ]

        elif name == "get_track":
            result = await sc_client.get_track(track_id=arguments["track_id"])

            return [
                TextContent(
                    type="text",
                    text=f"Track Information:\n\n"
                         f"Title: {result.get('title')}\n"
                         f"Artist: {result.get('user', {}).get('username')}\n"
                         f"URL: {result.get('permalink_url')}\n"
                         f"Duration: {result.get('duration', 0) / 1000:.1f}s\n"
                         f"Plays: {result.get('playback_count', 0)}\n"
                         f"Likes: {result.get('favoritings_count', 0)}\n"
                         f"Comments: {result.get('comment_count', 0)}\n"
                         f"Genre: {result.get('genre', 'N/A')}\n"
                         f"License: {result.get('license', 'N/A')}",
                )
            ]

        elif name == "delete_track":
            result = await sc_client.delete_track(track_id=arguments["track_id"])

            return [
                TextContent(
                    type="text",
                    text=f"✓ Track {result['track_id']} deleted successfully",
                )
            ]

        elif name == "list_my_tracks":
            tracks = await sc_client.list_my_tracks(limit=arguments.get("limit", 50))

            if not tracks:
                return [TextContent(type="text", text="No tracks found")]

            track_list = "\n\n".join([
                f"• {track.get('title')} (ID: {track.get('id')})\n"
                f"  URL: {track.get('permalink_url')}\n"
                f"  Plays: {track.get('playback_count', 0)} | "
                f"Likes: {track.get('favoritings_count', 0)}"
                for track in tracks
            ])

            return [
                TextContent(
                    type="text",
                    text=f"Your Tracks ({len(tracks)}):\n\n{track_list}",
                )
            ]

        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]

    except Exception as e:
        return [TextContent(type="text", text=f"Error: {str(e)}")]


async def main():
    """Run the SoundCloud MCP server."""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options(),
        )


if __name__ == "__main__":
    asyncio.run(main())
