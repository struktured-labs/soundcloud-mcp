# SoundCloud MCP Server

MCP (Model Context Protocol) server for uploading and managing SoundCloud tracks.

## Features

- **Upload tracks** - Upload audio files (MP3, WAV, FLAC) to SoundCloud
- **Get track info** - Retrieve detailed information about tracks
- **Delete tracks** - Remove tracks from your account
- **List tracks** - View all your uploaded tracks

## Installation

Using uv (recommended):

```bash
uv pip install -e .
```

Or with pip:

```bash
pip install -e .
```

## Configuration

Set the following environment variables:

```bash
export SOUNDCLOUD_OAUTH_TOKEN="your-oauth-token-here"
```

### Getting a SoundCloud OAuth Token

1. Go to [SoundCloud for Developers](https://developers.soundcloud.com/)
2. Register your application
3. Get your OAuth token with upload permissions
4. Set it as the `SOUNDCLOUD_OAUTH_TOKEN` environment variable

## Usage

### Running the Server

```bash
soundcloud-mcp
```

Or with uv:

```bash
uv run soundcloud-mcp
```

### MCP Tools

The server provides the following tools:

#### `upload_track`

Upload an audio file to SoundCloud.

**Parameters:**
- `file_path` (required) - Path to audio file (MP3, WAV, FLAC)
- `title` (required) - Track title
- `description` (optional) - Track description
- `genre` (optional) - Music genre
- `tag_list` (optional) - Space-separated tags (e.g., "dubstep electronic bass")
- `sharing` (optional) - "public", "private", or "unlisted" (default: "public")
- `license` (optional) - License type (default: "all-rights-reserved")
  - Options: `all-rights-reserved`, `cc-by`, `cc-by-sa`, `cc-by-nd`, `cc-by-nc`, `cc-by-nc-sa`, `cc-by-nc-nd`, `no-rights-reserved`

**Example:**
```json
{
  "file_path": "/path/to/track.flac",
  "title": "Dubstep Drops",
  "description": "Heavy dubstep track with wobble bass",
  "genre": "Dubstep",
  "tag_list": "dubstep electronic bass drops",
  "sharing": "public",
  "license": "cc-by"
}
```

#### `get_track`

Get information about a track.

**Parameters:**
- `track_id` (required) - SoundCloud track ID

#### `delete_track`

Delete a track from SoundCloud.

**Parameters:**
- `track_id` (required) - Track ID to delete

#### `list_my_tracks`

List your uploaded tracks.

**Parameters:**
- `limit` (optional) - Maximum number of tracks (default: 50)

## Integration with Claude Code

Add this server to your MCP configuration:

```json
{
  "mcpServers": {
    "soundcloud": {
      "command": "uv",
      "args": ["run", "soundcloud-mcp"],
      "cwd": "/path/to/soundcloud-mcp-server",
      "env": {
        "SOUNDCLOUD_OAUTH_TOKEN": "your-token-here"
      }
    }
  }
}
```

## Example Workflow

1. **Render LMMS project to FLAC:**
   ```python
   mcp__lmms_mcp__render(
       path="dubstep_drops.mmp",
       output_path="dubstep_drops.flac"
   )
   ```

2. **Upload to SoundCloud:**
   ```python
   mcp__soundcloud_mcp__upload_track(
       file_path="dubstep_drops.flac",
       title="Dubstep Drops",
       description="Heavy dubstep with pitch-dropping wobble bass",
       genre="Dubstep",
       tag_list="dubstep bass electronic ai-generated lmms",
       sharing="public",
       license="cc-by"
   )
   ```

3. **Get track stats:**
   ```python
   mcp__soundcloud_mcp__get_track(track_id=12345678)
   ```

## License

MIT License

## Author

Carmelo Piccione <struktured@strukturedlabs.com>
