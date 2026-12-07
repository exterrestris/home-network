from yt_dlp.extractor.vidyard import VidyardIE
from yt_dlp.utils import (
    float_or_none,
    int_or_none,
    qualities,
    str_or_none,
    unescapeHTML,
    url_or_none,
)
from yt_dlp.utils.traversal import traverse_obj


class _VidyardThumbsIE(VidyardIE, plugin_name='vidyardthumbs'):
    _THUMBNAIL_QUALITIES = ('small', 'normal')

    def _process_video_json(self, json_data, video_id):
        formats, subtitles = self._get_formats_and_subtitles(json_data['sources'], video_id)
        self._merge_subtitles(self._get_direct_subtitles(json_data.get('captions')), target=subtitles)

        def thumbnail(*, quality):
            preference = qualities(self._THUMBNAIL_QUALITIES)

            def process(url):
                return {'url': url, 'preference': preference(quality)} if url_or_none(url) else None
            return process

        return {
            **self._get_additional_metadata(json_data['facadeUuid']),
            **traverse_obj(json_data, {
                'id': ('facadeUuid', {str}),
                'display_id': ('videoId', {int}, {str_or_none}),
                'title': ('name', {str}),
                'description': ('description', {str}, {unescapeHTML}, filter),
                'duration': ((
                    ('milliseconds', {float_or_none(scale=1000)}),
                    ('seconds', {int_or_none})), any),
                'thumbnails': ('thumbnailUrls', (
                    ('normal', {thumbnail(quality='normal')}),
                    ('small', {thumbnail(quality='small')}),
                ), filter),
                'tags': ('tags', ..., 'name', {str}),
            }),
            'formats': formats,
            'subtitles': subtitles,
            'http_headers': self._HEADERS,
        }
