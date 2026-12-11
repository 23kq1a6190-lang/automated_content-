"""
Publishing integration placeholder.

Do not put access tokens in source code. Real publishing requires:
- an approved developer app and platform permissions,
- the correct account/page type,
- public media URLs where required,
- token refresh and error handling.

This starter deliberately does not claim to publish to social platforms.
"""
def publish_post(platform, caption, media_url=None):
    raise NotImplementedError(
        f"Real publishing for {platform} is not configured. Use simulation mode or implement "
        "the official platform API adapter after obtaining the required permissions."
    )
